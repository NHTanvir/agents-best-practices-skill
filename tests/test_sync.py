import shutil
from pathlib import Path

import pytest

from agents_best_practices_skill.sync import extract, main, render, sync

ROOT = Path(__file__).resolve().parent.parent


def make_repo(tmp_path: Path) -> Path:
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples" / "m.py").write_text("import os\n\n\ndef f(x):\n    return x\n\n\ndef g():\n    pass\n")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "a.md").write_text("Intro\n\n<!-- include: examples/m.py#f -->\n<!-- end include -->\n")
    return tmp_path


def test_extract_function_only():
    assert extract("def f(x):\n    return x\n\n\ndef g():\n    pass\n", "f") == "def f(x):\n    return x"
    with pytest.raises(KeyError):
        extract("x = 1\n", "missing")


def test_render_embeds_code(tmp_path: Path):
    root = make_repo(tmp_path)
    out = render(root, (root / "docs" / "a.md").read_text())
    assert "```python\ndef f(x):\n    return x\n```\n<!-- end include -->" in out


def test_sync_check_detects_drift(tmp_path: Path):
    root = make_repo(tmp_path)
    assert sync(root, check=True) == [root / "docs" / "a.md"]
    assert sync(root) == [root / "docs" / "a.md"]
    assert sync(root, check=True) == []
    (root / "examples" / "m.py").write_text("def f(x):\n    return x + 1\n")
    assert main(["--check", "--root", str(root)]) == 1
    assert main(["--root", str(root)]) == 0
    assert main(["--check", "--root", str(root)]) == 0


def test_repository_snippets_are_in_sync(tmp_path: Path):
    copy = tmp_path / "repo"
    shutil.copytree(ROOT / "examples", copy / "examples")
    shutil.copytree(ROOT / "skills", copy / "skills")
    assert sync(copy, check=True) == []
