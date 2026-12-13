#!/usr/bin/env python3
"""Standalone Isaac Sim robot simulator entrypoint.

Run with Isaac Sim's Python (from the Isaac Sim install root):

    ./python.sh /path/to/isaac_robot_sim/run_simulator.py
    ./python.sh /path/to/isaac_robot_sim/run_simulator.py --config config/default.yaml
    ./python.sh /path/to/isaac_robot_sim/run_simulator.py --headless --robot both

IMPORTANT: SimulationApp must be created before other isaacsim imports.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Isaac Sim robot simulator")
    parser.add_argument(
        "--config",
        type=str,
        default=str(Path(__file__).resolve().parent / "config" / "default.yaml"),
        help="Path to YAML config",
    )
    parser.add_argument("--headless", action="store_true", help="Run without GUI")
    parser.add_argument(
        "--robot",
        choices=["franka", "jetbot", "both"],
        default=None,
        help="Override robot.type from config",
    )
    parser.add_argument(
        "--mode",
        choices=["joint_demo", "hold_home", "velocity_demo"],
        default=None,
        help="Override control.mode from config",
    )
    parser.add_argument(
        "--cycles",
        type=int,
        default=None,
        help="Override control.demo_cycles",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    # Config load uses only stdlib + PyYAML (bundled with Isaac Sim / pip).
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from sim.config import load_config

    cfg = load_config(args.config)
    sim_cfg = cfg["simulation"]
    if args.headless:
        sim_cfg["headless"] = True
    if args.robot:
        cfg["robot"]["type"] = args.robot
    if args.mode:
        cfg.setdefault("control", {})["mode"] = args.mode
    if args.cycles is not None:
        cfg.setdefault("control", {})["demo_cycles"] = args.cycles

    from isaacsim import SimulationApp

    simulation_app = SimulationApp(
        {
            "headless": bool(sim_cfg.get("headless", False)),
            "width": int(sim_cfg.get("width", 1280)),
            "height": int(sim_cfg.get("height", 720)),
            "renderer": sim_cfg.get("renderer", "RayTracedLighting"),
        }
    )

    exit_code = 0
    try:
        exit_code = _run_world(cfg)
    except Exception as exc:  # noqa: BLE001
        print(f"[isaac_robot_sim] fatal error: {exc}", file=sys.stderr)
        exit_code = 1
    finally:
        simulation_app.close()
    return exit_code


def _run_world(cfg: dict) -> int:
    from sim.controllers import JointDemoController
    from sim.robots import spawn_franka, spawn_jetbot
    from sim.scene import create_world, setup_camera, setup_environment

    world = create_world(cfg["simulation"])
    setup_environment(world, cfg.get("scene", {}))
    setup_camera(cfg.get("camera"))

    robot_cfg = cfg["robot"]
    robot_type = robot_cfg.get("type", "franka")
    franka = None
    jetbot = None

    # Articulation handles are created from USD prims on the stage.
    # They are not Robot scene wrappers; keep local references and reset the World.
    if robot_type in ("franka", "both"):
        franka = spawn_franka(robot_cfg.get("franka", {}))
    if robot_type in ("jetbot", "both"):
        jetbot = spawn_jetbot(robot_cfg.get("jetbot", {}))

    control_cfg = cfg.get("control", {})
    controller = JointDemoController(
        mode=control_cfg.get("mode", "joint_demo"),
        franka=franka,
        jetbot=jetbot,
    )

    world.reset()

    if franka is not None:
        print(f"[franka] joints ({franka.num_joints}): {list(franka.joint_names)}")
    if jetbot is not None:
        print(f"[jetbot] joints ({jetbot.num_joints}): {list(jetbot.joint_names)}")

    cycles = int(control_cfg.get("demo_cycles", 4))
    steps = int(control_cfg.get("steps_per_cycle", 100))

    for cycle in range(cycles):
        label = controller.apply_cycle(cycle)
        print(f"[cycle {cycle}] {label}")
        for step in range(steps):
            world.step(render=True)
            if cycle == cycles - 1 and step % 20 == 0:
                snap = controller.snapshot()
                if "franka_joint_positions" in snap:
                    print("  franka q:", snap["franka_joint_positions"])
                if "jetbot_joint_positions" in snap:
                    print("  jetbot q:", snap["jetbot_joint_positions"])

    print("[isaac_robot_sim] done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
