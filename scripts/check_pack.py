"""Check skill pack token budgets, relative links, reference count and duplicate paragraphs."""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKILL_BUDGET = 2000
REFERENCE_BUDGET = 1500
PACK_BUDGET = 15000
MAX_REFERENCES = 8
MIN_DUP_WORDS = 10
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
FENCE = re.compile(r"^```.*?^```", re.S | re.M)


def estimate_tokens(text: str) -> int:
    return len(text) // 4


def paragraphs(text: str) -> list[str]:
    text = FENCE.sub("", text)
    blocks = [" ".join(b.split()) for b in re.split(r"\n\s*\n", text)]
    return [b for b in blocks if len(b.split()) >= MIN_DUP_WORDS and not b.startswith(("|", "<!--"))]


def check(root: Path) -> list[str]:
    errors: list[str] = []
    skill = root / "skills" / "agents-best-practices"
    refs = sorted((skill / "references").glob("*.md"))
    pack = [skill / "SKILL.md", *refs]
    if len(refs) > MAX_REFERENCES:
        errors.append(f"{len(refs)} references, limit is {MAX_REFERENCES}")
    total = 0
    for path in pack:
        text = path.read_text(encoding="utf-8")
        tokens = estimate_tokens(text)
        total += tokens
        limit = SKILL_BUDGET if path.name == "SKILL.md" else REFERENCE_BUDGET
        if tokens > limit:
            errors.append(f"{path.relative_to(root).as_posix()}: ~{tokens} tokens, limit {limit}")
        if path in refs and "## Checklist" not in text:
            errors.append(f"{path.relative_to(root).as_posix()}: missing '## Checklist'")
    if total > PACK_BUDGET:
        errors.append(f"pack: ~{total} tokens, limit {PACK_BUDGET}")
    docs = [*pack, *sorted((root / "docs").rglob("*.md")), root / "README.md"]
    seen: dict[str, str] = {}
    for path in [p for p in docs if p.exists()]:
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        for target in LINK.findall(FENCE.sub("", text)):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                errors.append(f"{rel}: broken link {target}")
        for para in paragraphs(text):
            if para in seen and seen[para] != rel:
                errors.append(f"{rel}: duplicate paragraph also in {seen[para]}: {para[:60]}...")
            seen.setdefault(para, rel)
    return errors


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    errors = check(root)
    for error in errors:
        print(error)
    if not errors:
        print("pack ok")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
