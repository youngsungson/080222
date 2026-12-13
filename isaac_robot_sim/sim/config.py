"""Load YAML simulation config with light validation and defaults."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "default.yaml"


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    if not config_path.is_file():
        raise FileNotFoundError(f"Config not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    if "simulation" not in data:
        raise ValueError("Config must include a 'simulation' section")
    if "robot" not in data:
        raise ValueError("Config must include a 'robot' section")

    # YAML may parse "1.0 / 60.0" as a string; normalize dt fields.
    sim = data["simulation"]
    for key in ("physics_dt", "rendering_dt"):
        value = sim.get(key)
        if isinstance(value, str) and "/" in value:
            left, right = value.split("/", 1)
            sim[key] = float(left.strip()) / float(right.strip())

    return data
