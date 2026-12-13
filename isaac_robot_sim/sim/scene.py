"""Build the simulation World and environment."""

from __future__ import annotations

from typing import Any

import carb
from isaacsim.core.api import World
from isaacsim.core.utils.stage import add_reference_to_stage
from isaacsim.core.utils.viewports import set_camera_view
from isaacsim.storage.native import get_assets_root_path


def create_world(sim_cfg: dict[str, Any]) -> World:
    physics_dt = float(sim_cfg.get("physics_dt", 1.0 / 60.0))
    rendering_dt = float(sim_cfg.get("rendering_dt", 1.0 / 60.0))
    units = float(sim_cfg.get("stage_units_in_meters", 1.0))
    return World(
        stage_units_in_meters=units,
        physics_dt=physics_dt,
        rendering_dt=rendering_dt,
    )


def setup_environment(world: World, scene_cfg: dict[str, Any]) -> None:
    environment = scene_cfg.get("environment", "ground_plane")

    if environment == "empty":
        return

    if environment == "ground_plane":
        world.scene.add_default_ground_plane()
        return

    if environment == "warehouse":
        assets_root = get_assets_root_path()
        if assets_root is None:
            carb.log_error("Could not find Isaac Sim assets folder; falling back to ground plane")
            world.scene.add_default_ground_plane()
            return
        warehouse_usd = scene_cfg.get(
            "warehouse_usd",
            "/Isaac/Environments/Simple_Warehouse/warehouse.usd",
        )
        add_reference_to_stage(
            usd_path=assets_root + warehouse_usd,
            prim_path="/World/Warehouse",
        )
        return

    raise ValueError(f"Unknown scene.environment: {environment!r}")


def setup_camera(camera_cfg: dict[str, Any] | None) -> None:
    if not camera_cfg:
        return
    eye = camera_cfg.get("eye", [2.5, 2.5, 1.5])
    target = camera_cfg.get("target", [0.0, 0.0, 0.5])
    set_camera_view(eye=eye, target=target)
