"""
Stage 2 Physics Controller: Pure Ground-Contact Motorized EPFL *RAVEN* Bipedal Walking, Steering & Jumping.
Zero invisible magic thrusters (`qfrc_applied` is strictly 0.0 on the free chassis!):
every step, balance Lean/Weight-Shift, yaw turn, crouch-catapult jump, flight retract, and talon grip
runs purely through the 12 leg joint servos and real ground contact forces.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from ..cad.build_stage2_leg_bench import (
    L1_FEMUR,
    L2_TIBIA,
    STAND_ANKLE_PITCH,
    STAND_FOOT_PITCH,
    STAND_HIP_PITCH,
    STAND_KNEE_PITCH,
)


def _quat_to_euler_xyz(q: np.ndarray) -> tuple[float, float, float]:
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    roll = math.atan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y))
    sinp = max(-1.0, min(1.0, 2.0 * (w * y - z * x)))
    pitch_up = -math.asin(sinp)
    yaw = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
    return roll, pitch_up, yaw


@dataclass
class Stage2LegTelemetry:
    mode: str
    pos_world: np.ndarray
    vel_world: np.ndarray
    forward_dist_m: float
    foot_clearance_m: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    hip_l_deg: float
    knee_l_deg: float
    ankle_l_deg: float
    talon_grip_deg: float


class Stage2LegBenchSim:
    """Runs the standalone 0.950 kg motorized RAVEN walking/jumping/perching leg bench at 2000 Hz."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parents[1]
        self.mjcf_path = mjcf_path or (here / "mjcf" / "stage2_legs_bench.xml")
        self.model = mujoco.MjModel.from_xml_path(str(self.mjcf_path))
        self.data = mujoco.MjData(self.model)
        self.dt = float(self.model.opt.timestep)

        def _jadr(name: str) -> int:
            return int(self.model.jnt_qposadr[mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name)])

        self.q_root = _jadr("root_freejoint")
        self.q_hip_l = _jadr("hip_pitch_l_joint")
        self.q_knee_l = _jadr("knee_pitch_l_joint")
        self.q_ank_l = _jadr("ankle_pitch_l_joint")
        self.q_toe_l = _jadr("toe_front_l_joint")
        self.id_chassis = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "bird_chassis")
        self.id_foot_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "foot_l")
        self.id_foot_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "foot_r")

        self._mode = "STAND"
        self._gait_phi = 0.0
        self._mode_t = 0.0
        self._walk_yaw_ref = 0.0
        self._start_x = -0.35
        self._flight_tuck = False
        self._talon_grip_req = False
        self.reset()

    @property
    def total_mass_kg(self) -> float:
        return float(np.sum(self.model.body_mass))

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        for jname, val in [
            ("hip_pitch_l_joint", STAND_HIP_PITCH),
            ("hip_pitch_r_joint", STAND_HIP_PITCH),
            ("knee_pitch_l_joint", STAND_KNEE_PITCH),
            ("knee_pitch_r_joint", STAND_KNEE_PITCH),
            ("ankle_pitch_l_joint", STAND_ANKLE_PITCH),
            ("ankle_pitch_r_joint", STAND_ANKLE_PITCH),
            ("foot_pitch_l_joint", STAND_FOOT_PITCH),
            ("foot_pitch_r_joint", STAND_FOOT_PITCH),
        ]:
            jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, jname)
            self.data.qpos[int(self.model.jnt_qposadr[jid])] = val

        self.data.ctrl[:] = 0.0
        self.data.ctrl[3] = 1.0  # SlowMo 1.0x
        self.data.ctrl[6] = STAND_HIP_PITCH
        self.data.ctrl[7] = STAND_HIP_PITCH
        self.data.ctrl[8] = STAND_KNEE_PITCH
        self.data.ctrl[9] = STAND_KNEE_PITCH
        self.data.ctrl[10] = STAND_ANKLE_PITCH
        self.data.ctrl[11] = STAND_ANKLE_PITCH
        self.data.ctrl[12] = STAND_FOOT_PITCH
        self.data.ctrl[13] = STAND_FOOT_PITCH

        self._mode = "STAND"
        self._gait_phi = 0.0
        self._mode_t = 0.0
        self._walk_yaw_ref = 0.0
        self._flight_tuck = False
        self._talon_grip_req = False
        mujoco.mj_forward(self.model, self.data)
        self._start_x = float(self.data.xpos[self.id_chassis][0])

    def set_flight_tuck(self, active: bool) -> None:
        self._flight_tuck = bool(active)

    def set_talon_grip(self, active: bool) -> None:
        self._talon_grip_req = bool(active)

    @staticmethod
    def _solve_2link_ik(x_target: float, z_drop: float, pitch_comp: float) -> tuple[float, float, float]:
        """Closed-form 2-link femur/tibia IK placing ankle at (x_target, -z_drop) in hip frame."""
        r = max(0.055, min(L1_FEMUR + L2_TIBIA - 0.006, math.hypot(x_target, z_drop)))
        ck = max(-1.0, min(1.0, (r * r - L1_FEMUR * L1_FEMUR - L2_TIBIA * L2_TIBIA) / (2.0 * L1_FEMUR * L2_TIBIA)))
        k_ang = math.acos(ck)
        h_ang = math.atan2(x_target, z_drop) + math.atan2(L2_TIBIA * math.sin(k_ang), L1_FEMUR + L2_TIBIA * ck)
        # Measured Jacobian: +ank pitches nose DOWN (-dpitch_up), stabilizing +pitch_up!
        ank_ang = 0.05 + (k_ang - h_ang) + pitch_comp
        return h_ang, k_ang, ank_ang

    def step(
        self,
        walk_speed: float | None = None,
        turn_steer: float | None = None,
        jump_trigger: float | None = None,
        flight_tuck: bool | None = None,
        talon_grip: bool | None = None,
    ) -> Stage2LegTelemetry:
        if walk_speed is not None:
            self.data.ctrl[0] = max(0.0, min(1.0, float(walk_speed)))
        if turn_steer is not None:
            self.data.ctrl[1] = max(-1.0, min(1.0, float(turn_steer)))
        if jump_trigger is not None:
            self.data.ctrl[2] = max(0.0, min(1.0, float(jump_trigger)))
        if flight_tuck is not None:
            self._flight_tuck = bool(flight_tuck)
        if talon_grip is not None:
            self._talon_grip_req = bool(talon_grip)

        walk_cmd = float(self.data.ctrl[0])
        steer_cmd = float(self.data.ctrl[1])
        jump_cmd = float(self.data.ctrl[2]) > 0.5

        pos_w = self.data.xpos[self.id_chassis].copy()
        vel_w = self.data.qvel[0:3].copy()
        # MuJoCo freejoint rotational qvel[3:6] is ALREADY in body-local frame (p, q, r)
        omega_body = self.data.qvel[3:6].copy()
        r_body = self.data.xmat[self.id_chassis].reshape(3, 3)
        roll, pitch_up, yaw = _quat_to_euler_xyz(self.data.xquat[self.id_chassis])
        roll_rate = float(omega_body[0])
        pitch_rate = float(omega_body[1])  # +q = nose down

        fl_pos = self.data.xpos[self.id_foot_l]
        fr_pos = self.data.xpos[self.id_foot_r]
        foot_l_z = float(fl_pos[2]) - 0.0085
        foot_r_z = float(fr_pos[2]) - 0.0085
        min_foot_z = max(0.0, min(foot_l_z, foot_r_z))
        on_ground = min_foot_z < 0.025

        # Mode transitions (zero fake forces — pure state machine driving leg joints!)
        if self._flight_tuck:
            self._mode = "FLIGHT_TUCK"
        elif self._mode == "FLIGHT_TUCK":
            self._mode = "STAND"

        if self._mode in ("STAND", "WALK"):
            if jump_cmd and on_ground:
                self._mode = "CROUCH_PRELOAD"
                self._mode_t = 0.0
            elif walk_cmd >= 0.05:
                if self._mode != "WALK":
                    self._gait_phi = 0.0
                    self._mode_t = 0.0
                    self._walk_yaw_ref = yaw
                self._mode = "WALK"
            else:
                self._mode = "STAND"
        elif self._mode == "CROUCH_PRELOAD":
            self._mode_t += self.dt
            if self._mode_t >= 0.16:
                self._mode = "CATAPULT_JUMP"
                self._mode_t = 0.0
        elif self._mode == "CATAPULT_JUMP":
            self._mode_t += self.dt
            if self._mode_t >= 0.22:
                self._mode = "AIR_LAND"
                self._mode_t = 0.0
                self.data.ctrl[2] = 0.0
        elif self._mode == "AIR_LAND":
            self._mode_t += self.dt
            if on_ground and self._mode_t > 0.12:
                self._mode = "WALK" if walk_cmd >= 0.05 else "STAND"
                self._mode_t = 0.0

        # Body-frame lateral velocity & Yaw-Invariant Support-Polygon COP stabilization:
        # Must project (pos_w - support_center_w) into body frame (r_body.T) so turning 90+ deg never corrupts Y balance!
        vel_body = r_body.T @ vel_w
        p_feet_mid_w = 0.5 * (fl_pos + fr_pos)
        pitch_bal = +0.62 * pitch_up - 0.14 * pitch_rate

        def _lat_ctrl(p_support_w: np.ndarray, y_target_offset: float) -> float:
            rel_body = r_body.T @ (pos_w - p_support_w)
            y_err = float(rel_body[1]) - y_target_offset
            return max(-0.28, min(0.28, +2.6 * y_err + 0.55 * float(vel_body[1]) - 0.22 * roll - 0.08 * roll_rate))

        abd_l = abd_r = 0.0
        hip_yaw_l = hip_yaw_r = 0.0
        hip_l = hip_r = STAND_HIP_PITCH
        knee_l = knee_r = STAND_KNEE_PITCH
        ank_l = ank_r = STAND_ANKLE_PITCH
        foot_l = foot_r = STAND_FOOT_PITCH
        toe_cmd = 0.85 if self._talon_grip_req else 0.0

        if self._mode == "STAND":
            # Active closed-loop ankle & hip pitch + COP lateral tracking maintain stationary ZMP balance
            u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
            abd_l = max(-0.28, min(0.28, -0.05 + u_lat))
            abd_r = max(-0.28, min(0.28, +0.05 + u_lat))
            hip_l, knee_l, ank_l = self._solve_2link_ik(-0.005 + 0.035 * pitch_bal, 0.135, 0.70 * pitch_bal)
            hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
            foot_l = -0.05 + 0.75 * pitch_bal
            foot_r = foot_l

        elif self._mode == "WALK":
            self._mode_t += self.dt
            gait_hz = 1.70 + 0.45 * walk_cmd
            self._gait_phi = (self._gait_phi + 2.0 * math.pi * gait_hz * self.dt) % (2.0 * math.pi)
            ramp = min(1.0, self._mode_t / 0.22)

            s_ph = math.sin(self._gait_phi)
            sw_l_raw = max(0.0, (s_ph - 0.28) / 0.72)
            sw_r_raw = max(0.0, (-s_ph - 0.28) / 0.72)
            w_st_l = 1.0 - min(1.0, 2.5 * sw_l_raw)
            w_st_r = 1.0 - min(1.0, 2.5 * sw_r_raw)
            w_tot = max(0.01, w_st_l + w_st_r)
            p_support_w = (w_st_l * fl_pos + w_st_r * fr_pos) / w_tot

            inward_bias = 0.070 * ramp
            y_cop_target = -0.014 * s_ph * ramp
            u_lat = _lat_ctrl(p_support_w, y_cop_target)

            # Differential stride + gentle heading stabilizer when straight (keep hip_yaw=0 so bent knees never kick sideways)
            yaw_drive = steer_cmd + 0.35 * float(omega_body[2]) * (1.0 - min(1.0, abs(steer_cmd) * 3.0))
            stride_l = 0.042 * ramp * max(0.35, min(1.38, 1.0 + 0.58 * yaw_drive))
            stride_r = 0.042 * ramp * max(0.35, min(1.38, 1.0 - 0.58 * yaw_drive))
            hip_yaw_l = 0.0
            hip_yaw_r = 0.0

            def _leg_traj(phi: float, stride: float) -> tuple[float, float, float, float, float]:
                sw = max(0.0, (math.sin(phi) - 0.28) / 0.72)
                lift = 0.022 * (sw ** 0.72) * ramp
                x_t = -0.005 - stride * math.cos(phi) + 0.035 * pitch_bal
                z_drop = 0.132 - lift
                h_a, k_a, an_a = self._solve_2link_ik(x_t, z_drop, 0.65 * pitch_bal)
                ft_a = -0.05 + 0.75 * pitch_bal + 0.24 * sw
                return h_a, k_a, an_a, ft_a, sw

            hip_l, knee_l, ank_l, foot_l, sw_l = _leg_traj(self._gait_phi, stride_l)
            hip_r, knee_r, ank_r, foot_r, sw_r = _leg_traj(self._gait_phi + math.pi, stride_r)
            capture_abd = max(-0.18, min(0.18, +0.45 * float(vel_body[1]) - 0.25 * roll))
            abd_l = max(-0.28, min(0.28, w_st_l * (-inward_bias + u_lat) + (1.0 - w_st_l) * (-inward_bias + 0.04 + capture_abd)))
            abd_r = max(-0.28, min(0.28, w_st_r * (+inward_bias + u_lat) + (1.0 - w_st_r) * (+inward_bias - 0.04 + capture_abd)))

        elif self._mode == "CROUCH_PRELOAD":
            abd_l = abd_r = _lat_ctrl(p_feet_mid_w, 0.0)
            hip_l = hip_r = 1.28
            knee_l = knee_r = 2.12
            ank_l = ank_r = 1.05
            foot_l = foot_r = -0.18
            toe_cmd = 0.10

        elif self._mode == "CATAPULT_JUMP":
            # Explosive extension of hip + knee + elastic ankle launches 0.950 kg cleanly off floor!
            hip_l = hip_r = -0.16
            knee_l = knee_r = 0.14
            ank_l = ank_r = -0.28
            foot_l = foot_r = +0.24
            toe_cmd = 0.25

        elif self._mode == "AIR_LAND":
            abd_l = abd_r = 0.5 * _lat_ctrl(p_feet_mid_w, 0.0)
            hip_l = hip_r = STAND_HIP_PITCH + 0.12
            knee_l = knee_r = STAND_KNEE_PITCH + 0.18
            ank_l = ank_r = STAND_ANKLE_PITCH + 0.08
            foot_l = foot_r = STAND_FOOT_PITCH - 0.08
            toe_cmd = 0.15 if on_ground else 0.35

        elif self._mode == "FLIGHT_TUCK":
            # Aerodynamic belly-keel tuck with curled claws for zero-drag cruise flight
            hip_l = hip_r = -0.35
            knee_l = knee_r = 2.25
            ank_l = ank_r = 1.65
            foot_l = foot_r = -0.55
            toe_cmd = 0.95

        # Write strictly joint actuator targets; zero fake root body force ever!
        self.data.qfrc_applied[:] = 0.0
        self.data.ctrl[4] = abd_l
        self.data.ctrl[5] = abd_r
        self.data.ctrl[6] = hip_l
        self.data.ctrl[7] = hip_r
        self.data.ctrl[8] = knee_l
        self.data.ctrl[9] = knee_r
        self.data.ctrl[10] = ank_l
        self.data.ctrl[11] = ank_r
        self.data.ctrl[12] = foot_l
        self.data.ctrl[13] = foot_r
        self.data.ctrl[14] = toe_cmd
        self.data.ctrl[15] = toe_cmd
        self.data.ctrl[16] = hip_yaw_l
        self.data.ctrl[17] = hip_yaw_r

        mujoco.mj_step(self.model, self.data)

        pos_now = self.data.xpos[self.id_chassis].copy()
        vel_now = self.data.qvel[0:3].copy()
        r_now, p_now, y_now = _quat_to_euler_xyz(self.data.xquat[self.id_chassis])
        fl_z = float(self.data.xpos[self.id_foot_l][2]) - 0.0085
        fr_z = float(self.data.xpos[self.id_foot_r][2]) - 0.0085

        return Stage2LegTelemetry(
            mode=self._mode,
            pos_world=pos_now,
            vel_world=vel_now,
            forward_dist_m=float(pos_now[0]) - self._start_x,
            foot_clearance_m=max(0.0, min(fl_z, fr_z)),
            roll_deg=math.degrees(r_now),
            pitch_deg=math.degrees(p_now),
            yaw_deg=math.degrees(y_now),
            hip_l_deg=math.degrees(float(self.data.qpos[self.q_hip_l])),
            knee_l_deg=math.degrees(float(self.data.qpos[self.q_knee_l])),
            ankle_l_deg=math.degrees(float(self.data.qpos[self.q_ank_l])),
            talon_grip_deg=math.degrees(float(self.data.qpos[self.q_toe_l])),
        )
