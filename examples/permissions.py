"""Permission levels and a policy that decides allow, ask or deny per call."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any


class Level(Enum):
    READ = "read"
    WRITE = "write"
    EXTERNAL = "external"


class Decision(Enum):
    ALLOW = "allow"
    ASK = "ask"
    DENY = "deny"


class Policy:
    def __init__(self, workspace: Path, auto_allow: frozenset[Level] = frozenset({Level.READ}),
                 denied_tools: frozenset[str] = frozenset()) -> None:
        self.workspace = workspace.resolve()
        self.auto_allow = auto_allow
        self.denied_tools = denied_tools

    def decide(self, tool_name: str, level: Level, args: dict[str, Any]) -> Decision:
        if tool_name in self.denied_tools:
            return Decision.DENY
        path = args.get("path")
        if isinstance(path, str) and not self._inside_workspace(path):
            return Decision.DENY
        return Decision.ALLOW if level in self.auto_allow else Decision.ASK

    def _inside_workspace(self, path: str) -> bool:
        target = (self.workspace / path).resolve()
        return target == self.workspace or self.workspace in target.parents
