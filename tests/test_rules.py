import json
from pathlib import Path

import pytest

from agents_best_practices_skill.cli import lint_path, main
from agents_best_practices_skill.rules import lint_text

FIXTURES = Path(__file__).parent / "fixtures"


def rules_in(name: str) -> dict[str, list[int]]:
    path = FIXTURES / name
    found: dict[str, list[int]] = {}
    for f in lint_text(path.as_posix(), path.read_text(encoding="utf-8"), path.suffix):
        found.setdefault(f.rule, []).append(f.line)
    return found


@pytest.fixture(scope="module")
def risky() -> dict[str, list[int]]:
    return rules_in("risky_agent.py")


@pytest.fixture(scope="module")
def safe() -> dict[str, list[int]]:
    return rules_in("safe_agent.py")


def test_safe_python_fixture_is_clean(safe):
    assert safe == {}


def test_safe_typescript_fixture_is_clean():
    assert rules_in("safe_agent.ts") == {}


def test_rule_dynamic_eval_of_model_output(risky):
    assert risky["AB001"] == [19]
    assert rules_in("risky_agent.ts")["AB001"] == [8]


def test_rule_shell_with_model_input(risky):
    assert risky["AB002"] == [20, 21]
    assert rules_in("risky_agent.ts")["AB002"] == [7]


def test_rule_uncapped_model_loop(risky):
    assert risky["AB003"] == [16]
    assert rules_in("risky_agent.ts")["AB003"] == [4]


def test_rule_tool_without_schema(risky):
    assert risky["AB004"] == [8]


def test_rule_secret_in_prompt(risky):
    assert risky["AB005"] == [22]
    leaked = lint_text("a.py", 'key = "sk-' + "a" * 24 + '"\n', ".py")
    assert [f.rule for f in leaked] == ["AB005"]


def test_rule_missing_timeout(risky):
    assert risky["AB006"] == [23]
    assert set(rules_in("risky_agent.ts")["AB006"]) == {5, 9}


def test_rule_auto_approve_flags(risky):
    assert risky["AB007"] == [25]
    assert rules_in("settings.json") == {"AB007": [3]}
    shell = lint_text("run.sh", "claude -p 'fix' --dangerously-skip-permissions\n", ".sh")
    assert [f.rule for f in shell] == ["AB007"]


def test_comment_lines_are_skipped():
    assert lint_text("a.py", "# eval(response) with shell=True\n", ".py") == []


def test_suppression_requires_reason():
    found = rules_in("suppressed.py")
    assert found == {"AB006": [4]}
    finding = lint_text("s.py", (FIXTURES / "suppressed.py").read_text(), ".py")[0]
    assert "reason is required" in finding.message


def test_unknown_extension_ignored():
    assert lint_text("notes.md", "eval(response)", ".md") == []


def test_cli_exit_codes_and_formats(capsys):
    assert main(["lint", str(FIXTURES / "safe_agent.py")]) == 0
    assert main(["lint", str(FIXTURES / "risky_agent.py")]) == 1
    capsys.readouterr()
    assert main(["lint", str(FIXTURES / "risky_agent.py"), "--fail-on", "high", "--json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert {"path", "line", "rule", "severity", "message"} == set(data[0])
    assert main(["lint", str(FIXTURES / "suppressed.py"), "--fail-on", "medium"]) == 0
    capsys.readouterr()
    main(["lint", str(FIXTURES / "settings.json"), "--format", "github"])
    assert capsys.readouterr().out.startswith("::error file=")
    assert main(["lint", "does-not-exist"]) == 2
    assert main(["bogus"]) == 2


def test_text_format_line(capsys):
    main(["lint", str(FIXTURES / "settings.json")])
    out = capsys.readouterr().out.strip()
    assert out.endswith("settings.json:3 AB007 high auto-approve or permission-bypass flag")


def test_lint_directory_walks_fixtures():
    rules = {f.rule for f in lint_path(FIXTURES)}
    assert rules == {"AB001", "AB002", "AB003", "AB004", "AB005", "AB006", "AB007"}
