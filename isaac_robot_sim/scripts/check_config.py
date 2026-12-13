#!/usr/bin/env python3
"""Validate YAML config without launching Isaac Sim."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sim.config import load_config  # noqa: E402


def main() -> int:
    cfg = load_config(ROOT / "config" / "default.yaml")
    assert "simulation" in cfg
    assert "robot" in cfg
    assert cfg["robot"]["type"] in {"franka", "jetbot", "both"}
    assert isinstance(cfg["simulation"]["physics_dt"], (int, float))
    print("config ok:", ROOT / "config" / "default.yaml")
    print("  robot.type =", cfg["robot"]["type"])
    print("  scene.environment =", cfg.get("scene", {}).get("environment"))
    print("  control.mode =", cfg.get("control", {}).get("mode"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
