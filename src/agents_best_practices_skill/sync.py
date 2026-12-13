"""Embed example code into Markdown between include markers; --check fails on drift."""

from __future__ import annotations

import argparse
import re
from collections.abc import Sequence
from pathlib import Path

BLOCK = re.compile(r"(<!-- include: (?P<src>[^#\s]+)#(?P<name>\w+) -->\n)(?P<body>.*?)(<!-- end include -->)", re.S)
DOC_DIRS = ("skills", "docs")


def extract(source: str, name: str) -> str:
    lines = source.splitlines()
    start = next((i for i, line in enumerate(lines) if re.match(rf"(def|class) {name}\b", line)), None)
    if start is None:
        raise KeyError(f"{name} not found")
    end = start + 1
    while end < len(lines) and (not lines[end].strip() or lines[end][0] in " \t)"):
        end += 1
    while end > start and not lines[end - 1].strip():
        end -= 1
    return "\n".join(lines[start:end])


def render(root: Path, text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        code = extract((root / match["src"]).read_text(encoding="utf-8"), match["name"])
        return f"{match.group(1)}```python\n{code}\n```\n{match.group(5)}"

    return BLOCK.sub(replace, text)


def markdown_files(root: Path) -> list[Path]:
    files = [root / "README.md"] if (root / "README.md").exists() else []
    for folder in DOC_DIRS:
        files.extend(sorted((root / folder).rglob("*.md")))
    return files


def sync(root: Path, check: bool = False) -> list[Path]:
    changed: list[Path] = []
    for path in markdown_files(root):
        text = path.read_text(encoding="utf-8")
        new = render(root, text)
        if new != text:
            changed.append(path)
            if not check:
                path.write_text(new, encoding="utf-8")
    return changed


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="abp-sync", description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if any embedded snippet is stale")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    changed = sync(args.root, args.check)
    for path in changed:
        print(f"{'stale' if args.check else 'updated'}: {path.relative_to(args.root).as_posix()}")
    return 1 if args.check and changed else 0


if __name__ == "__main__":
    raise SystemExit(main())
