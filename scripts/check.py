"""Validate the kit: Mermaid diagrams render, ADRs and ARB reviews have their required
sections, the standards catalog names only the four real systems (and real files in them),
and every relative link resolves.

    python3 scripts/check.py                 # full check, renders every Mermaid block
    python3 scripts/check.py --skip-mermaid  # structure checks only (no Node needed)

Mermaid blocks are rendered one by one with the official CLI (`npx -y
@mermaid-js/mermaid-cli`), which parses each diagram in a headless browser and exits
nonzero on a syntax error. Set REPOS_ROOT to the folder holding the four system repos
(default: this repo's parent) so evidence paths are checked against real files.
"""

import argparse
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOS_ROOT = Path(os.environ.get("REPOS_ROOT", ROOT.parent))
SYSTEMS = {"vuln-triage-lab", "licensing-workflow-api", "mcp-guardrail-gateway", "aws-platform-baseline"}
MMDC = ["npx", "-y", "@mermaid-js/mermaid-cli@11.4.2"]
ADR_SECTIONS = ["Status", "Context", "Decision", "Alternatives considered", "Consequences", "Source"]
REVIEW_SECTIONS = ["Request", "Checklist results", "Consulted", "Communication"]
DECISIONS = {"Approved as proposed", "Approved with conditions", "Deferred", "Rejected"}
STATUSES = {"Approved", "Contain", "Retire"}

errors: list[str] = []


def docs() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.md") if ".git" not in p.parts)


def mermaid_blocks() -> list[tuple[Path, int, str]]:
    out = []
    for p in docs():
        for i, m in enumerate(re.finditer(r"```mermaid\n(.*?)```", p.read_text(), re.S), 1):
            out.append((p, i, m.group(1)))
    return out


def render(block: tuple[Path, int, str], tmp: Path) -> tuple[str, bool, str]:
    path, i, text = block
    name = f"{path.relative_to(ROOT)}#{i}"
    src = tmp / (re.sub(r"\W", "_", name) + ".mmd")
    src.write_text(text)
    r = subprocess.run(MMDC + ["-q", "-i", str(src), "-o", str(src.with_suffix(".svg"))],
                       capture_output=True, text=True, timeout=300)
    ok = r.returncode == 0 and src.with_suffix(".svg").exists()
    return name, ok, (r.stderr.strip().splitlines() or [""])[-1]


def check_mermaid() -> int:
    blocks = mermaid_blocks()
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(4) as pool:
        results = list(pool.map(lambda b: render(b, Path(d)), blocks))
    for name, ok, msg in results:
        if not ok:
            errors.append(f"mermaid: {name} failed to render: {msg}")
    return len(blocks)


def sections(text: str) -> list[str]:
    return re.findall(r"^## (.+)$", text, re.M)


def check_adrs() -> int:
    adrs = sorted((ROOT / "adr").glob("[0-9][0-9][0-9][0-9]-*.md"))
    for p in adrs:
        have = sections(p.read_text())
        missing = [s for s in ADR_SECTIONS if s not in have]
        if missing:
            errors.append(f"adr: {p.name} missing sections: {', '.join(missing)}")
    return len(adrs)


def check_reviews() -> int:
    reviews = sorted((ROOT / "governance" / "reviews").glob("ARB-*.md"))
    for p in reviews:
        text = p.read_text()
        missing = [s for s in REVIEW_SECTIONS if s not in sections(text)]
        if missing:
            errors.append(f"review: {p.name} missing sections: {', '.join(missing)}")
        m = re.search(r"\*\*Decision:\*\* \*\*(.+?)\*\*", text)
        if not m or m.group(1) not in DECISIONS:
            errors.append(f"review: {p.name} has no valid decision line")
    return len(reviews)


def table_rows(text: str, header_start: str) -> list[list[str]]:
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(header_start))
    rows = []
    for l in lines[start + 2:]:
        if not l.startswith("|"):
            break
        rows.append([c.strip() for c in l.strip("|").split("|")])
    return rows


def check_catalog() -> tuple[int, int]:
    rows = table_rows((ROOT / "standards" / "technology-standards.md").read_text(), "| ID |")
    ids, evidence_checked = set(), 0
    for sid, tech, _cat, status, _why, systems, evidence in rows:
        if sid in ids:
            errors.append(f"catalog: duplicate {sid}")
        ids.add(sid)
        if status not in STATUSES:
            errors.append(f"catalog: {sid} has unknown status {status!r}")
        for s in (x.strip() for x in systems.split(",")):
            if s not in SYSTEMS:
                errors.append(f"catalog: {sid} names unknown system {s!r}")
        for ref in (x.strip() for x in evidence.split(",")):
            repo, _, rel = ref.partition(":")
            if repo not in SYSTEMS or not rel:
                errors.append(f"catalog: {sid} evidence {ref!r} is not repo:path")
            elif (REPOS_ROOT / repo).is_dir():
                evidence_checked += 1
                if not (REPOS_ROOT / repo / rel).exists():
                    errors.append(f"catalog: {sid} evidence file missing: {ref}")
    inv = table_rows((ROOT / "architecture" / "reference-architecture.md").read_text(), "| System | Component |")
    for system, comp, _tech, sid in inv:
        if system.lower().replace(" ", "-") not in SYSTEMS:
            errors.append(f"inventory: unknown system {system!r}")
        if sid not in ids:
            errors.append(f"inventory: {system} / {comp} cites {sid}, not in the catalog")
    return len(rows), evidence_checked


def check_links() -> int:
    n = 0
    for p in docs():
        for target in re.findall(r"\]\(([^)#]+?)(?:#[^)]*)?\)", p.read_text()):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            n += 1
            if not (p.parent / target).exists():
                errors.append(f"link: {p.relative_to(ROOT)} -> {target} does not exist")
    return n


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-mermaid", action="store_true")
    args = ap.parse_args()
    report = []
    if args.skip_mermaid:
        report.append(f"mermaid blocks: {len(mermaid_blocks())} found, rendering skipped")
    else:
        report.append(f"mermaid blocks rendered: {check_mermaid()}")
    report.append(f"ADRs checked: {check_adrs()}")
    report.append(f"ARB reviews checked: {check_reviews()}")
    n, ev = check_catalog()
    report.append(f"catalog entries: {n}, evidence files verified: {ev}")
    report.append(f"relative links checked: {check_links()}")
    print("\n".join(report))
    if errors:
        print(f"\nFAIL: {len(errors)} problem(s)")
        print("\n".join(f"- {e}" for e in errors))
        sys.exit(1)
    print("\nOK")


if __name__ == "__main__":
    main()
