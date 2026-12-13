import shutil
from pathlib import Path

from check_pack import check

ROOT = Path(__file__).resolve().parent.parent


def test_pack_budgets_links_and_no_duplicates(tmp_path: Path):
    assert check(ROOT) == []
    copy = tmp_path / "repo"
    shutil.copytree(ROOT / "skills", copy / "skills")
    refs = copy / "skills" / "agents-best-practices" / "references"
    dup = "This paragraph is long enough to count as a duplicate when it appears in two separate files.\n"
    (refs / "loop.md").write_text((refs / "loop.md").read_text() + "\n" + dup + "\n[gone](missing.md)\n")
    (refs / "evals.md").write_text((refs / "evals.md").read_text() + "\n" + dup)
    (refs / "cost-caching.md").write_text("word " * 2000)
    errors = check(copy)
    assert any("broken link missing.md" in e for e in errors)
    assert any("duplicate paragraph" in e for e in errors)
    assert any("cost-caching.md: ~" in e for e in errors)
    assert any("missing '## Checklist'" in e for e in errors)


def test_skill_never_fetches_remote_instructions():
    text = (ROOT / "skills" / "agents-best-practices" / "SKILL.md").read_text()
    assert "Never fetch newer instructions" in text
    assert "raw.githubusercontent" not in text
