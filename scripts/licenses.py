"""Software license inventory for the three systems, from their installed dependencies.

    REPOS_ROOT=~/dev python3 scripts/licenses.py           # summary; exit 1 on a policy failure
    REPOS_ROOT=~/dev python3 scripts/licenses.py --write   # also rewrite governance/license-inventory.csv

Sources, read-only:
- Python systems: the repo's own .venv interpreter walks importlib.metadata from the declared
  requirements (requirements.txt, or pyproject.toml dependencies and the dev extra), following
  each package's Requires-Dist with environment markers evaluated. License comes from
  License-Expression, then License, then the "License ::" trove classifiers.
- .NET system: `dotnet list package --include-transitive --format json`, then the <license> or
  <licenseUrl> element of each package's .nuspec in the local NuGet cache (run `dotnet restore`).

Each license is classified per the open source license standard (STD-26, standards/open-source-license-standard.md):
permissive, weak copyleft, strong copyleft, or unknown. The run fails if a runtime dependency is
strong copyleft, or if any dependency is unknown and has no recorded review in REVIEWED.
"""

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOS_ROOT = Path(os.environ.get("REPOS_ROOT", ROOT.parent)).expanduser()
NUGET = Path(os.environ.get("NUGET_PACKAGES", Path.home() / ".nuget" / "packages"))
CSV_OUT = ROOT / "governance" / "license-inventory.csv"

PERMISSIVE = {"MIT", "MIT-CMU", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0", "ISC", "PSF-2.0",
              "Python-2.0", "0BSD", "Unlicense", "Zlib", "HPND", "CC0-1.0", "MIT-0"}
WEAK = {"LGPL-2.1", "LGPL-2.1-only", "LGPL-2.1-or-later", "LGPL-3.0", "LGPL-3.0-only",
        "LGPL-3.0-or-later", "MPL-2.0", "EPL-2.0", "CDDL-1.0"}
STRONG = {"GPL-2.0", "GPL-2.0-only", "GPL-2.0-or-later", "GPL-3.0", "GPL-3.0-only",
          "GPL-3.0-or-later", "AGPL-3.0", "AGPL-3.0-only", "AGPL-3.0-or-later"}
RANK = {"permissive": 0, "weak copyleft": 1, "unknown": 2, "strong copyleft": 3}

# Free-text License fields and trove classifiers seen in the venvs, mapped to SPDX ids.
ALIASES = {
    "mit license": "MIT", "mit": "MIT", "the mit license": "MIT",
    "bsd license": "BSD-3-Clause", "bsd": "BSD-3-Clause", "new bsd license": "BSD-3-Clause",
    "bsd-3-clause": "BSD-3-Clause", "3-clause bsd license": "BSD-3-Clause",
    "apache software license": "Apache-2.0", "apache 2.0": "Apache-2.0",
    "apache license 2.0": "Apache-2.0", "apache-2.0": "Apache-2.0", "apache 2": "Apache-2.0",
    "mozilla public license 2.0 (mpl 2.0)": "MPL-2.0", "mpl-2.0": "MPL-2.0",
    "python software foundation license": "PSF-2.0", "isc license (iscl)": "ISC", "isc": "ISC",
    "the unlicense (unlicense)": "Unlicense",
}

# Unknown licenses that were looked at by hand, with the decision. Keyed by (system, package, version), so
# a new version, whose terms may differ, needs its own review.
REVIEWED: dict[tuple[str, str, str], str] = {
    ("licensing-workflow-api", "Microsoft.Data.SqlClient.SNI.runtime", "6.0.3"):
        "Microsoft Software License Terms (proprietary, Distributable Code); Windows-only native SNI pulled in "
        "by Microsoft.Data.SqlClient; allowed for internal deployment, publish for linux-x64 to drop it",
    ("licensing-workflow-api", "Microsoft.Identity.Client.NativeInterop", "0.20.6"):
        "Microsoft Software License Terms (proprietary, no distribution right); MSAL broker interop pulled in "
        "by Microsoft.Data.SqlClient for interactive sign-in, which the API does not use; internal deployment only",
    ("licensing-workflow-api", "xunit.abstractions", "2.0.3"):
        "licenseUrl points to the xunit repo license (Apache-2.0, same as xunit 2.9.3's nuspec); test only",
}

PY_WALKER = r"""
import json, sys
from importlib import metadata
from pip._vendor.packaging.requirements import Requirement
from pip._vendor.packaging.utils import canonicalize_name


def applies(req, extras):
    # A requirement applies if it has no marker, or its marker holds for an extra the parent asked for.
    return req.marker is None or any(req.marker.evaluate({"extra": e}) for e in (sorted(extras) or [""]))


roots = json.loads(sys.argv[1])  # [[requirement string, scope], ...]
seen, missing = {}, []
queue = [(Requirement(r), s, True) for r, s in roots]
queue = [q for q in queue if applies(q[0], set())]
while queue:
    req, scope, direct = queue.pop(0)
    key = canonicalize_name(req.name)
    try:
        dist = metadata.distribution(req.name)
    except metadata.PackageNotFoundError:
        missing.append(req.name)
        continue
    children = [c for c in map(Requirement, dist.requires or []) if applies(c, req.extras)]
    if key in seen:
        row = seen[key]
        row["direct"] = row["direct"] or direct
        promote = scope == "runtime" and row["scope"] != "runtime"
        new_extras = set(req.extras) - row["_extras"]
        if not promote and not new_extras:
            continue
        row["_extras"] |= set(req.extras)
        if promote:
            row["scope"] = "runtime"
    else:
        md = dist.metadata
        seen[key] = {
            "name": md["Name"], "version": dist.version, "scope": scope, "direct": direct,
            "expression": md.get("License-Expression") or "",
            "license": (md.get("License") or "").strip(),
            "classifiers": [c for c in md.get_all("Classifier") or [] if c.startswith("License ::")],
            "_extras": set(req.extras),
        }
    queue += [(c, scope, False) for c in children]  # children inherit the scope of the path that reached them
for row in seen.values():
    row.pop("_extras")
print(json.dumps({"packages": list(seen.values()), "missing": missing}))
"""


def spdx(text: str) -> str:
    t = text.strip()
    return ALIASES.get(t.lower(), t)


def classify(expr: str) -> str:
    """Class of an SPDX expression. AND binds tighter than OR, as in the SPDX spec, and parentheses group.
    OR takes the most permissive option, AND the most restrictive, and "X WITH exception" is classed as X."""
    tokens = re.findall(r"\(|\)|[^\s()]+", expr)
    if not tokens:
        return "unknown"
    pos = 0

    def peek() -> str | None:
        return tokens[pos] if pos < len(tokens) else None

    def take() -> str:
        nonlocal pos
        pos += 1
        return tokens[pos - 1]

    def parse_or() -> str:
        options = [parse_and()]
        while peek() == "OR":
            take()
            options.append(parse_and())
        return min(options, key=RANK.get)

    def parse_and() -> str:
        terms = [parse_term()]
        while peek() == "AND":
            take()
            terms.append(parse_term())
        return max(terms, key=RANK.get)

    def parse_term() -> str:
        tok = take() if peek() is not None else ")"
        if tok == "(":
            inner = parse_or()
            if peek() != ")":
                raise ValueError("unbalanced parentheses")
            take()
            return inner
        if tok in (")", "AND", "OR", "WITH"):
            raise ValueError(f"unexpected {tok!r}")
        if peek() == "WITH":
            take(), take()
        lic = tok.removesuffix("+")
        if lic in PERMISSIVE:
            return "permissive"
        if lic in WEAK:
            return "weak copyleft"
        if lic in STRONG:
            return "strong copyleft"
        return "unknown"

    try:
        result = parse_or()
    except (ValueError, IndexError):
        return "unknown"
    return result if pos == len(tokens) else "unknown"


def python_license(p: dict) -> tuple[str, str]:
    """(SPDX-ish license, where it came from)."""
    if p["expression"]:
        return p["expression"], "License-Expression"
    lic = p["license"]
    if lic and "\n" not in lic and len(lic) < 80 and lic.upper() != "UNKNOWN":
        return spdx(lic), "License"
    if p["classifiers"]:
        names = [spdx(c.split("::")[-1]) for c in p["classifiers"]]
        return " OR ".join(sorted(set(names))), "classifier"
    if lic:  # full license text in the License field: recognize the common ones
        head = lic[:400].lower()
        for needle, sid in (("mit license", "MIT"), ("permission is hereby granted, free of charge", "MIT"),
                            ("apache license", "Apache-2.0"), ("redistribution and use in source", "BSD-3-Clause")):
            if needle in head:
                return sid, "License text"
    return "", "none"


def python_roots(repo: Path) -> list[tuple[str, str]]:
    if (repo / "pyproject.toml").exists():
        proj = tomllib.loads((repo / "pyproject.toml").read_text())["project"]
        roots = [(r, "runtime") for r in proj.get("dependencies", [])]
        roots += [(r, "dev") for r in proj.get("optional-dependencies", {}).get("dev", [])]
        return roots
    lines = [l.split("#")[0].strip() for l in (repo / "requirements.txt").read_text().splitlines()]
    return [(l, requirement_scope(l)) for l in lines if l]


# A requirements.txt has no dev section, so test tools are recognized by name.
DEV_TOOLS = re.compile(r"^(pytest(-[\w-]+)?|hypothesis|coverage|ruff|mypy|black|flake8)$", re.I)


def requirement_scope(line: str) -> str:
    name = re.match(r"[A-Za-z0-9._-]+", line).group(0)
    return "dev" if DEV_TOOLS.match(name) else "runtime"


def python_inventory(system: str) -> list[dict]:
    repo = REPOS_ROOT / system
    py = repo / ".venv" / "bin" / "python"
    if not py.exists():
        raise SystemExit(f"{system}: no .venv at {py}; create it and install the project first")
    r = subprocess.run([str(py), "-I", "-c", PY_WALKER, json.dumps(python_roots(repo))],
                       capture_output=True, text=True, check=True)
    data = json.loads(r.stdout)
    if data["missing"]:
        raise SystemExit(f"{system}: declared but not installed in .venv: {', '.join(data['missing'])}")
    rows = []
    for p in data["packages"]:
        lic, source = python_license(p)
        rows.append({"system": system, "ecosystem": "PyPI", "package": p["name"], "version": p["version"],
                     "direct": p["direct"], "scope": p["scope"], "license": lic, "source": source})
    return rows


def nuspec_license(pkg: str, version: str) -> tuple[str, str]:
    d = NUGET / pkg.lower() / version.lower()
    spec = d / f"{pkg.lower()}.nuspec"
    if not spec.exists():
        return "", "nuspec missing (run dotnet restore)"
    root = ET.parse(spec).getroot()
    ns = {"n": root.tag.split("}")[0].strip("{")}
    lic = root.find(".//n:metadata/n:license", ns)
    if lic is not None and lic.get("type") == "expression":
        return lic.text.strip(), "nuspec license expression"
    if lic is not None and lic.get("type") == "file":
        text = (d / lic.text.strip()).read_text(errors="replace")[:400].lower()
        if "permission is hereby granted, free of charge" in text or "mit license" in text:
            return "MIT", "nuspec license file"
        if "apache license" in text:
            return "Apache-2.0", "nuspec license file"
        return "", f"nuspec license file {lic.text.strip()} (not recognized)"
    url = root.find(".//n:metadata/n:licenseUrl", ns)
    if url is not None and url.text:
        m = re.match(r"https?://licenses\.nuget\.org/(.+)$", url.text.strip())
        if m:
            return m.group(1), "nuspec licenseUrl"
        return "", f"licenseUrl {url.text.strip()}"
    return "", "none"


def dotnet_inventory(system: str) -> list[dict]:
    repo = REPOS_ROOT / system
    sln = next(iter(sorted(repo.glob("*.sln*"))))
    r = subprocess.run(["dotnet", "list", str(sln), "package", "--include-transitive", "--format", "json"],
                       capture_output=True, text=True, check=True)
    found: dict[tuple[str, str], dict] = {}
    for proj in json.loads(r.stdout)["projects"]:
        scope = "dev" if "/tests/" in proj["path"] else "runtime"
        for fw in proj.get("frameworks", []):
            for direct, key in ((True, "topLevelPackages"), (False, "transitivePackages")):
                for p in fw.get(key, []):
                    k = (p["id"].lower(), p["resolvedVersion"])
                    row = found.get(k)
                    if row and (row["scope"] == "runtime" or scope == "dev"):
                        row["direct"] = row["direct"] or (direct and row["scope"] == scope)
                        continue
                    lic, source = nuspec_license(p["id"], p["resolvedVersion"])
                    found[k] = {"system": system, "ecosystem": "NuGet", "package": p["id"],
                                "version": p["resolvedVersion"], "direct": direct, "scope": scope,
                                "license": lic, "source": source}
    return list(found.values())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help=f"rewrite {CSV_OUT.relative_to(ROOT)}")
    args = ap.parse_args()

    rows = (python_inventory("vuln-triage-lab") + dotnet_inventory("licensing-workflow-api")
            + python_inventory("mcp-guardrail-gateway"))
    failures = []
    for row in rows:
        row["class"] = classify(row["license"])
        key = (row["system"], row["package"], row["version"])
        row["review"] = REVIEWED.get(key, "")
        if row["class"] == "strong copyleft" and row["scope"] == "runtime":
            failures.append(f"{row['system']}: {row['package']} {row['version']} is {row['license']} (runtime)")
        elif row["class"] == "unknown" and not row["review"]:
            failures.append(f"{row['system']}: {row['package']} {row['version']} has no recognized license "
                            f"({row['source']})")
    rows.sort(key=lambda r: (r["system"], r["scope"] != "runtime", not r["direct"], r["package"].lower()))

    print("| System | Packages | Direct | Transitive | Runtime | Dev/test | Permissive | Weak copyleft | Strong copyleft | Unknown |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for system in sorted({r["system"] for r in rows}):
        rs = [r for r in rows if r["system"] == system]
        c = Counter(r["class"] for r in rs)
        direct = sum(r["direct"] for r in rs)
        runtime = sum(r["scope"] == "runtime" for r in rs)
        print(f"| {system} | {len(rs)} | {direct} | {len(rs) - direct} | {runtime} | {len(rs) - runtime} | "
              f"{c['permissive']} | {c['weak copyleft']} | {c['strong copyleft']} | {c['unknown']} |")
    print(f"\nLicenses: {dict(Counter(r['license'] or '(none)' for r in rows).most_common())}")
    flagged = [r for r in rows if r["class"] != "permissive"]
    if flagged:
        print("\nNot permissive:")
        for r in flagged:
            print(f"- {r['system']}: {r['package']} {r['version']} ({r['scope']}): "
                  f"{r['license'] or '(none)'} [{r['class']}] from {r['source']}"
                  + (f"; reviewed: {r['review']}" if r["review"] else ""))

    if args.write:
        with CSV_OUT.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["system", "ecosystem", "package", "version", "direct", "scope",
                                              "license", "class", "source", "review"], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print(f"\nwrote {CSV_OUT.relative_to(ROOT)} ({len(rows)} rows)")

    if failures:
        print(f"\nFAIL: {len(failures)} license policy problem(s)")
        print("\n".join(f"- {f}" for f in failures))
        sys.exit(1)
    print("\nOK: no disallowed or unreviewed licenses")


if __name__ == "__main__":
    main()
