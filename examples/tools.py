"""Typed tool definitions with a small JSON-Schema subset validator."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from permissions import Level

_TYPES: dict[str, type | tuple[type, ...]] = {
    "string": str, "integer": int, "number": (int, float), "boolean": bool,
    "array": list, "object": dict,
}


@dataclass
class Tool:
    name: str
    description: str
    schema: dict[str, Any]
    level: Level
    fn: Callable[[dict[str, Any]], str]


def validate_args(schema: dict[str, Any], args: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    props: dict[str, Any] = schema.get("properties", {})
    for key in schema.get("required", []):
        if key not in args:
            errors.append(f"missing required argument {key!r}")
    for key, value in args.items():
        if key not in props:
            if schema.get("additionalProperties", True) is False:
                errors.append(f"unexpected argument {key!r}")
            continue
        expected = _TYPES[props[key]["type"]]
        if isinstance(value, bool) and props[key]["type"] in ("integer", "number"):
            errors.append(f"{key!r} must be {props[key]['type']}")
        elif not isinstance(value, expected):
            errors.append(f"{key!r} must be {props[key]['type']}")
        elif "enum" in props[key] and value not in props[key]["enum"]:
            errors.append(f"{key!r} must be one of {props[key]['enum']}")
    return errors


def call_tool(tools: dict[str, Tool], name: str, args: dict[str, Any]) -> str:
    tool = tools.get(name)
    if tool is None:
        return f"error: unknown tool {name!r}; available: {sorted(tools)}"
    errors = validate_args(tool.schema, args)
    if errors:
        return "error: invalid arguments: " + "; ".join(errors)
    return tool.fn(args)
