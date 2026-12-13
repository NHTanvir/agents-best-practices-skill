"""Seven line-based heuristic rules for risky patterns in agent harness code."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

SEVERITIES = ("low", "medium", "high")
CODE_EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".mts", ".cts", ".tsx", ".jsx"}
CONFIG_EXTS = {".json", ".yml", ".yaml", ".toml", ".sh", ".bash", ".env"}
RULES = {
    "AB001": ("high", "dynamic evaluation of model output"),
    "AB002": ("high", "shell execution with model or interpolated input"),
    "AB003": ("medium", "model loop without an iteration cap"),
    "AB004": ("medium", "tool definition without an input schema"),
    "AB005": ("high", "secret interpolated into a prompt"),
    "AB006": ("low", "model or HTTP call without a timeout"),
    "AB007": ("high", "auto-approve or permission-bypass flag"),
}

TAINT = re.compile(
    r"\b\w*(response|completion|output|reply|result|content|message|llm|model|generated|"
    r"tool_call|tool_input|arguments|args|answer|choice)\w*\b", re.I)
INTERP = re.compile(r"""\bf["']|\$\{|\.format\(|["']\s*\+|\+\s*\w|%\s*\(|\s%\s*\w""")
NONLITERAL_ARG = re.compile(r"\(\s*[A-Za-z_]")
EVAL = re.compile(r"(?<![\w.])(eval|exec)\s*\(\s*[^)\s]|\bnew\s+Function\s*\(|\bvm\.run\w*\(")
SHELL = re.compile(
    r"shell\s*[=:]\s*(True|true)|\bos\.(system|popen)\s*\(|\bsubprocess\.getoutput\s*\(|"
    r"\b(execSync|exec)\s*\(\s*[`\w]")
LOOP = re.compile(r"^\s*(while\s+(True|1)\s*:|while\s*\(\s*(true|1)\s*\)|for\s*\(\s*;\s*;\s*\))")
MODEL_CALL = re.compile(
    r"\.(create|complete|completion|generate|generate_content|invoke|chat|stream|run)\s*\(|"
    r"\b(completion|chat|generate|call_model|call_llm|llm)\s*\(", re.I)
CAP = re.compile(r"\b(max_\w+|\w*_max\b|max[A-Z]\w*|limit|budget|cap|iteration\w*|step\w*|turn\w*)\b")
NAME_KEY = re.compile(r"""^\s*["']?name["']?\s*[:=]""")
DESC_KEY = re.compile(r"""["']?description["']?\s*[:=]""")
SCHEMA_KEY = re.compile(r"""["']?(parameters|input_schema|inputSchema|schema|args_schema|argsSchema)["']?\s*[:=]""")
PROMPT = re.compile(r"\b\w*(prompt|system|instructions|messages|content)\w*\b", re.I)
SECRET = re.compile(r"\b\w*(api_?key|secret|password|passwd|access_token|auth_token|bearer)\w*\b", re.I)
KEY_LITERAL = re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36})\b")
HTTP_CALL = re.compile(
    r"\b(requests|httpx)\.(get|post|put|patch|delete|head|request)\s*\(|\burlopen\s*\(|(?<![\w.])fetch\s*\(")
SDK_CALL = re.compile(r"\.(messages|completions|responses)\.create\s*\(")
TIMEOUT = re.compile(r"\b(timeout|signal|AbortSignal)\b", re.I)
AUTO_APPROVE = re.compile(
    r"bypassPermissions|"  # harness-lint: ignore AB007 pattern definition
    r"--dangerously-skip-permissions|"  # harness-lint: ignore AB007 pattern definition
    r"--dangerously-bypass-approvals-and-sandbox|"  # harness-lint: ignore AB007 pattern definition
    r"\bauto_?approve\w*\s*[=:]\s*(True|true)")
IGNORE = re.compile(r"harness-lint:\s*ignore\s+(AB\d{3})(?:\s+(\S.*))?")


@dataclass
class Finding:
    path: str
    line: int
    rule: str
    severity: str
    message: str

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def _is_comment(line: str) -> bool:
    stripped = line.lstrip()
    return stripped.startswith(("#", "//", "*", "/*"))


def _call_text(lines: list[str], start: int, max_lines: int = 12) -> str:
    text, depth, seen = "", 0, False
    for line in lines[start:start + max_lines]:
        text += line + "\n"
        for ch in line:
            if ch == "(":
                depth, seen = depth + 1, True
            elif ch == ")":
                depth -= 1
        if seen and depth <= 0:
            break
    return text


def _loop_body(lines: list[str], start: int, max_lines: int = 40) -> list[str]:
    indent = len(lines[start]) - len(lines[start].lstrip())
    body: list[str] = []
    for line in lines[start + 1:start + 1 + max_lines]:
        if line.strip() and len(line) - len(line.lstrip()) <= indent and not line.strip().startswith("}"):
            break
        body.append(line)
        if line.strip().startswith("}") and len(line) - len(line.lstrip()) <= indent:
            break
    return body


def check_line_rules(lines: list[str], index: int, code: bool) -> list[str]:
    line = lines[index]
    hits: list[str] = []
    if AUTO_APPROVE.search(line):
        hits.append("AB007")
    if not code:
        return hits
    if EVAL.search(line) and TAINT.search(line.split("(", 1)[-1]):
        hits.append("AB001")
    if SHELL.search(line) and (TAINT.search(line) or INTERP.search(line) or NONLITERAL_ARG.search(line)):
        hits.append("AB002")
    if LOOP.search(line):
        body = _loop_body(lines, index)
        if any(MODEL_CALL.search(b) for b in body) and not any(CAP.search(b) for b in body):
            hits.append("AB003")
    if NAME_KEY.search(line):
        window = lines[max(index - 3, 0):index + 12]
        if any(DESC_KEY.search(w) for w in window) and not any(SCHEMA_KEY.search(w) for w in window):
            hits.append("AB004")
    if KEY_LITERAL.search(line) or (PROMPT.search(line) and SECRET.search(line) and INTERP.search(line)):
        hits.append("AB005")
    if HTTP_CALL.search(line) or SDK_CALL.search(line):
        if not TIMEOUT.search(_call_text(lines, index)):
            hits.append("AB006")
    return hits


def lint_text(path: str, text: str, suffix: str) -> list[Finding]:
    code = suffix in CODE_EXTS
    if not code and suffix not in CONFIG_EXTS:
        return []
    lines = text.splitlines()
    tool_file = "tool" in text.lower()
    findings: list[Finding] = []
    for i, line in enumerate(lines):
        if code and _is_comment(line):
            continue
        ignored = {m.group(1) for m in IGNORE.finditer(line) if m.group(2)}
        bare = {m.group(1) for m in IGNORE.finditer(line) if not m.group(2)}
        for rule in check_line_rules(lines, i, code):
            if rule in ignored or (rule == "AB004" and not tool_file):
                continue
            severity, message = RULES[rule]
            if rule in bare:
                message += " (suppression ignored: a reason is required)"
            findings.append(Finding(path, i + 1, rule, severity, message))
    return findings
