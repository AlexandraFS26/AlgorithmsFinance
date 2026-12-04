"""Shared test configuration loaded without third-party YAML packages."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from config_loader import load_config


@pytest.fixture(scope="session")
def settings() -> dict[str, Any]:
    """Return reproducibility settings from the project configuration."""
    config_path = Path(__file__).parents[1] / "00_config" / "config.yaml"
    return load_config(config_path)

