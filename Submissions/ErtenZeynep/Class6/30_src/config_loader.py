"""Load the project's flat YAML configuration using only the standard library."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any


def _parse_scalar(raw_value: str) -> Any:
    """Parse one value from the restricted configuration format."""
    if raw_value == "null":
        return None
    try:
        return ast.literal_eval(raw_value)
    except (SyntaxError, ValueError):
        return raw_value


def load_config(config_path: Path) -> dict[str, Any]:
    """Load flat key-value settings in O(lines) time and O(keys) memory."""
    parsed: dict[str, Any] = {}
    for source_line in config_path.read_text(encoding="utf-8").splitlines():
        line = source_line.strip()
        if not line or line.startswith("#"):
            continue
        key, raw_value = line.split(":", maxsplit=1)
        parsed[key.strip()] = _parse_scalar(raw_value.strip())
    return parsed

