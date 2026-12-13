"""Simple joint / velocity demos for Franka and Jetbot."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from isaacsim.core.prims import Articulation


@dataclass
class JointDemoController:
    """Cycle through home / pose / velocity targets for demo robots."""

    mode: str = "joint_demo"
    franka: Articulation | None = None
    jetbot: Articulation | None = None

    # Franka: 7 arm DOF + 2 gripper fingers (common Panda layout)
    franka_home: np.ndarray = None  # type: ignore[assignment]
    franka_reach: np.ndarray = None  # type: ignore[assignment]
    jetbot_drive: np.ndarray = None  # type: ignore[assignment]
    jetbot_stop: np.ndarray = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.franka_home is None:
            self.franka_home = np.array(
                [[0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]],
                dtype=np.float64,
            )
        if self.franka_reach is None:
            self.franka_reach = np.array(
                [[-1.5, 0.0, 0.0, -1.5, 0.0, 1.5, 0.5, 0.04, 0.04]],
                dtype=np.float64,
            )
        if self.jetbot_drive is None:
            self.jetbot_drive = np.array([[1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]], dtype=np.float64)
        if self.jetbot_stop is None:
            self.jetbot_stop = np.zeros_like(self.jetbot_drive)

    def apply_cycle(self, cycle_index: int) -> str:
        """Apply targets for one outer demo cycle. Returns a short status label."""
        if self.mode == "hold_home":
            self._hold_home()
            return "hold_home"

        if self.mode == "velocity_demo":
            return self._velocity_demo(cycle_index)

        # default: joint_demo
        return self._joint_demo(cycle_index)

    def _hold_home(self) -> None:
        if self.franka is not None:
            self._set_franka_positions(self.franka_home)
        if self.jetbot is not None:
            self.jetbot.set_joint_velocities(self.jetbot_stop)

    def _joint_demo(self, cycle_index: int) -> str:
        moving = cycle_index % 2 == 1
        if self.franka is not None:
            target = self.franka_reach if moving else self.franka_home
            self._set_franka_positions(target)
        if self.jetbot is not None:
            velocities = self.jetbot_drive if moving else self.jetbot_stop
            self.jetbot.set_joint_velocities(velocities)
        return "moving" if moving else "home"

    def _velocity_demo(self, cycle_index: int) -> str:
        if self.jetbot is None:
            return "no_jetbot"
        moving = cycle_index % 2 == 1
        self.jetbot.set_joint_velocities(self.jetbot_drive if moving else self.jetbot_stop)
        if self.franka is not None:
            self._set_franka_positions(self.franka_home)
        return "drive" if moving else "stop"

    def _set_franka_positions(self, target: np.ndarray) -> None:
        assert self.franka is not None
        num_joints = int(getattr(self.franka, "num_joints", None) or self.franka.num_dof)
        if target.shape[1] != num_joints:
            # Truncate or pad so older / newer Franka USD DOF counts still work.
            adjusted = np.zeros((1, num_joints), dtype=np.float64)
            cols = min(num_joints, target.shape[1])
            adjusted[:, :cols] = target[:, :cols]
            self.franka.set_joint_positions(adjusted)
        else:
            self.franka.set_joint_positions(target)

    def snapshot(self) -> dict[str, Any]:
        data: dict[str, Any] = {}
        if self.franka is not None:
            data["franka_joint_positions"] = self.franka.get_joint_positions()
            data["franka_joint_names"] = list(self.franka.joint_names)
        if self.jetbot is not None:
            data["jetbot_joint_positions"] = self.jetbot.get_joint_positions()
            data["jetbot_joint_names"] = list(self.jetbot.joint_names)
        return data
