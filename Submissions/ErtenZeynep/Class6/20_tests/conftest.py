"""Shared test configuration loaded without third-party YAML packages."""

from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import pytest


def _parse_scalar(raw_value: str) -> Any:
    """Parse the flat YAML subset used by this project."""
    if raw_value == "null":
        return None
    try:
        return ast.literal_eval(raw_value)
    except (SyntaxError, ValueError):
        return raw_value


@pytest.fixture(scope="session")
def settings() -> dict[str, Any]:
    """Return reproducibility settings from the project configuration."""
    config_path = Path(__file__).parents[1] / "00_config" / "config.yaml"
    parsed: dict[str, Any] = {}
    for source_line in config_path.read_text(encoding="utf-8").splitlines():
        line = source_line.strip()
        if not line or line.startswith("#"):
            continue
        key, raw_value = line.split(":", maxsplit=1)
        parsed[key.strip()] = _parse_scalar(raw_value.strip())
    return parsed

