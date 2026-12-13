"""NVIDIA Jetbot mobile robot spawn helpers."""

from __future__ import annotations

from typing import Any

import carb
import numpy as np
from isaacsim.core.prims import Articulation
from isaacsim.core.utils.stage import add_reference_to_stage
from isaacsim.storage.native import get_assets_root_path


def spawn_jetbot(cfg: dict[str, Any]) -> Articulation:
    """Add a Jetbot USD reference and return its Articulation handle."""
    assets_root = get_assets_root_path()
    if assets_root is None:
        carb.log_error("Could not find Isaac Sim assets folder (Nucleus)")
        raise RuntimeError("Isaac Sim assets root path is unavailable")

    # Asset layout differs slightly across Isaac Sim versions; try common paths.
    usd_rel = cfg.get("usd", "/Isaac/Robots/NVIDIA/Jetbot/jetbot.usd")
    prim_path = cfg.get("prim_path", "/World/Jetbot")
    position = np.array([cfg.get("position", [1.5, 0.0, 0.035])], dtype=np.float64)

    candidates = [
        usd_rel,
        "/Isaac/Robots_Multiphysics/NVIDIA/Jetbot/jetbot.usda",
        "/Isaac/Robots/Jetbot/jetbot.usd",
    ]

    last_error: Exception | None = None
    for rel in candidates:
        try:
            add_reference_to_stage(usd_path=assets_root + rel, prim_path=prim_path)
            last_error = None
            break
        except Exception as exc:  # noqa: BLE001 - asset path probing
            last_error = exc
            continue
    if last_error is not None:
        raise RuntimeError(
            "Failed to load Jetbot USD. Update robot.jetbot.usd in config "
            f"to match your Isaac Sim install. Last error: {last_error}"
        ) from last_error

    car = Articulation(prim_paths_expr=prim_path, name="Jetbot")
    car.set_world_poses(positions=position)
    return car
