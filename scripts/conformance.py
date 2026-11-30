"""Measure how well the three systems conform to the SDLC gates in
governance/sdlc-governance.md, by reading their actual repos (read-only).

    REPOS_ROOT=~/dev python3 scripts/conformance.py

Prints a Markdown table: one row per system, one column per gate, and the count of
required gates that fail (violations). Required gates depend on exposure: an
internet-facing system needs every gate; a local, single-user tool needs fewer.
"""

import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOS_ROOT = Path(os.environ.get("REPOS_ROOT", ROOT.parent)).expanduser()

# Exposure tier per system, from the reference architecture.
SYSTEMS = {
    "vuln-triage-lab": "local",
    "mcp-guardrail-gateway": "local",
    "licensing-workflow-api": "internet",  # target state in Azure
}
GATES = ["G1 CI", "G2 tests", "G3 SCA", "G4 SAST", "G5 secrets", "G6 pinned actions",
         "G7 locked deps", "G8 .env ignored"]
REQUIRED = {
    "local": {"G7 locked deps", "G8 .env ignored"},
    "internet": set(GATES),
}


def workflows(repo: Path) -> str:
    wf = repo / ".github" / "workflows"
    return "\n".join(p.read_text() for p in sorted(wf.glob("*.y*ml"))) if wf.is_dir() else ""


def locked(repo: Path) -> bool:
    if any((repo / f).exists() for f in ("package-lock.json", "pnpm-lock.yaml", "yarn.lock",
                                          "poetry.lock", "uv.lock", "requirements.lock")):
        return True
    reqs = repo / "requirements.txt"
    if reqs.exists():
        lines = [l.split("#")[0].strip() for l in reqs.read_text().splitlines()]
        return all("==" in l for l in lines if l)
    csproj = list(repo.rglob("*.csproj"))
    if csproj:  # NuGet: exact versions on every PackageReference count as pinned
        refs = re.findall(r'PackageReference Include="[^"]+" Version="([^"]+)"',
                          "".join(p.read_text() for p in csproj))
        return bool(refs) and all(re.fullmatch(r"\d+(\.\d+)*", v) for v in refs)
    return False


def env_ignored(repo: Path) -> bool:
    gi = repo / ".gitignore"
    if not gi.exists():
        return False
    pats = {l.strip() for l in gi.read_text().splitlines()}
    return bool(pats & {".env", ".env*", ".env.*", "*.env"})


def evaluate(repo: Path) -> dict[str, bool | None]:
    wf = workflows(repo)
    uses = re.findall(r"uses:\s*([^\s#]+)", wf)
    third_party = [u for u in uses if not u.startswith("./")]
    return {
        "G1 CI": bool(wf),
        "G2 tests": bool(re.search(r"pytest|dotnet test|npm test|node --test", wf)),
        "G3 SCA": bool(re.search(r"pip-audit|dotnet list package --vulnerable|npm audit|trivy", wf)),
        "G4 SAST": bool(re.search(r"semgrep|codeql", wf, re.I)),
        "G5 secrets": bool(re.search(r"gitleaks|trufflehog", wf, re.I)),
        "G6 pinned actions": (all(re.search(r"@[0-9a-f]{40}$", u) for u in third_party)
                              if third_party else None),
        "G7 locked deps": locked(repo),
        "G8 .env ignored": env_ignored(repo),
    }


def main() -> None:
    print("| System | Tier | " + " | ".join(GATES) + " | Required gates failed |")
    print("|---" * (len(GATES) + 3) + "|")
    checks = passed = req_checks = req_passed = 0
    for name, tier in SYSTEMS.items():
        repo = REPOS_ROOT / name
        if not repo.is_dir():
            print(f"| {name} | {tier} | " + " | ".join(["not found"] * len(GATES)) + " | n/a |")
            continue
        res = evaluate(repo)
        cells, viol = [], 0
        for g in GATES:
            v = res[g]
            if v is None:  # gate does not apply (no third-party actions to pin)
                cells.append("n/a")
                continue
            req = g in REQUIRED[tier]
            checks += 1
            passed += v
            if req:
                req_checks += 1
                req_passed += v
                viol += not v
            cells.append(("pass" if v else "FAIL") if req else ("yes" if v else "no"))
        print(f"| {name} | {tier} | " + " | ".join(cells) + f" | {viol} |")
    print()
    print(f"Required gates passed: {req_passed} of {req_checks} "
          f"({100 * req_passed / req_checks:.0f}%). Violations: {req_checks - req_passed}. "
          f"All gate checks passed: {passed} of {checks}.")


if __name__ == "__main__":
    main()
