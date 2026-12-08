"""Preflight auditor for Dark Factory Hackathon submission compliance."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
MANDATES = [
    ROOT / "mandates/seat-01-architect.md",
    ROOT / "mandates/seat-02-builder.md",
    ROOT / "mandates/seat-03-verifier.md",
]

SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{30,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]


def main() -> int:
    errors = []

    if not (ROOT / "FACTORY.md").exists():
        errors.append("Missing FACTORY.md in repo root.")

    for m in MANDATES:
        if not m.exists():
            errors.append(f"Missing mandate file: {m.relative_to(ROOT)}")
            continue
        txt = m.read_text(encoding="utf-8")
        if "[HANDOFF ->" not in txt and "[GATE_PASS ->" not in txt:
            errors.append(f"Mandate missing structured handoff tag: {m.name}")
        if len(txt.split()) < 100:
            errors.append(f"Mandate too thin (<100 words): {m.name}")

    # Secret scan across repo
    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and p.suffix in {".md", ".py", ".js", ".ts", ".json", ".yml", ".yaml", ".env"}:
            content = p.read_text(encoding="utf-8", errors="ignore")
            for pat in SECRET_PATTERNS:
                if pat.search(content):
                    errors.append(f"Potential secret detected in {p.relative_to(ROOT)}")

    if errors:
        print("PREFLIGHT FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"PREFLIGHT PASSED: {len(MANDATES)} generic seat mandates, FACTORY.md, and 0 secret leaks verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
