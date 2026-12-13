"""harness-lint command line: lint <path> [--format text|json|github]."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

from .rules import CODE_EXTS, CONFIG_EXTS, SEVERITIES, Finding, lint_text

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".tox", ".mypy_cache"}


def iter_files(root: Path) -> Iterator[Path]:
    if root.is_file():
        yield root
        return
    for path in sorted(root.rglob("*")):
        if path.is_file() and not SKIP_DIRS.intersection(path.relative_to(root).parts[:-1]):
            if path.suffix in CODE_EXTS or path.suffix in CONFIG_EXTS:
                yield path


def lint_path(root: Path) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        findings.extend(lint_text(path.as_posix(), text, path.suffix))
    return findings


def render(findings: list[Finding], fmt: str) -> str:
    if fmt == "json":
        return json.dumps([f.as_dict() for f in findings], indent=2)
    if fmt == "github":
        level = {"high": "error", "medium": "warning", "low": "notice"}
        return "\n".join(
            f"::{level[f.severity]} file={f.path},line={f.line},title={f.rule}::{f.message}" for f in findings)
    return "\n".join(f"{f.path}:{f.line} {f.rule} {f.severity} {f.message}" for f in findings)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="harness-lint", description="Find risky patterns in agent harness code.")
    sub = parser.add_subparsers(dest="command", required=True)
    lint = sub.add_parser("lint", help="lint a file or directory")
    lint.add_argument("path", type=Path)
    lint.add_argument("--format", choices=("text", "json", "github"), default="text")
    lint.add_argument("--json", action="store_const", const="json", dest="format", help="same as --format json")
    lint.add_argument("--fail-on", choices=SEVERITIES, default="low")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2
    if not args.path.exists():
        print(f"harness-lint: no such path: {args.path}", file=sys.stderr)
        return 2
    findings = lint_path(args.path)
    output = render(findings, args.format)
    if output:
        print(output)
    threshold = SEVERITIES.index(args.fail_on)
    return 1 if any(SEVERITIES.index(f.severity) >= threshold for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
