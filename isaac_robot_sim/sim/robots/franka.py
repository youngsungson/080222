"""Franka Emika Panda arm spawn helpers."""

from __future__ import annotations

from typing import Any

import carb
import numpy as np
from isaacsim.core.prims import Articulation
from isaacsim.core.utils.stage import add_reference_to_stage
from isaacsim.storage.native import get_assets_root_path


def spawn_franka(cfg: dict[str, Any]) -> Articulation:
    """Add a Franka Panda USD reference and return its Articulation handle."""
    assets_root = get_assets_root_path()
    if assets_root is None:
        carb.log_error("Could not find Isaac Sim assets folder (Nucleus)")
        raise RuntimeError("Isaac Sim assets root path is unavailable")

    usd_rel = cfg.get("usd", "/Isaac/Robots/FrankaRobotics/FrankaPanda/franka.usd")
    prim_path = cfg.get("prim_path", "/World/Franka")
    position = np.array([cfg.get("position", [0.0, 0.0, 0.0])], dtype=np.float64)

    add_reference_to_stage(usd_path=assets_root + usd_rel, prim_path=prim_path)
    arm = Articulation(prim_paths_expr=prim_path, name="Franka")
    arm.set_world_poses(positions=position)
    return arm
