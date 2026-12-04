"""
Stage 3 Clean Lab Integrated Bird Simulator (2000 Hz MuJoCo):
Combines:
  - Stage 1 Foldable Feathered Wings (30 Z-staggered feathers, natural cranked soar pose, M-swoop, compact 0.37m walk fold)
  - Stage 2 Motorized RAVEN Walking/Jumping Legs (zero fake walking forces on chassis!)
  - Dual 24:1 X2830 motors + closed-loop RPM governor + sliding 145g 3S LiPo + 24-strip DeLaurier unsteady aero
  - Flat gridded test arena with optional Lab Headwind Breeze (0..12 m/s) for seamless jump-takeoff -> flap -> soar -> swoop -> flare testing.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from aquila_sim_v2.core.aerodynamics import AeroOutput, UnsteadyOrnithopterAero
from ..cad.build_stage1_wing_bench import (
    PRIMARY_SPECS,
    SECONDARY_SPECS,
    SH_SWEEP_MAX_RAD,
    TERTIAL_SPECS,
)
from ..cad.build_stage2_leg_bench import (
    L1_FEMUR,
    L2_TIBIA,
    STAND_ANKLE_PITCH,
    STAND_FOOT_PITCH,
    STAND_HIP_PITCH,
    STAND_KNEE_PITCH,
)
from ..step01_motor.motor_model import MotorTelemetry, SunnyskyX2830Motor, load_assembly_specs


def _quat_to_euler_xyz(q: np.ndarray) -> tuple[float, float, float]:
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    roll = math.atan2(2.0 * (w * x + y * z), 1.0 - 2.0 * (x * x + y * y))
    sinp = max(-1.0, min(1.0, 2.0 * (w * y - z * x)))
    pitch_up = -math.asin(sinp)
    yaw = math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))
    return roll, pitch_up, yaw


@dataclass
class Stage3Telemetry:
    mode: str
    motor_l: MotorTelemetry
    motor_r: MotorTelemetry
    aero: AeroOutput
    pos_world: np.ndarray
    vel_world: np.ndarray
    airspeed_mps: float
    altitude_m: float
    foot_clearance_m: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    flap_hz: float
    fold_pct: float
    wingspan_m: float
    battery_slide_mm: float
    pin_err_mm: float


class Stage3IntegratedSim:
    """Runs the complete combined Aquila Orni-2 prototype inside the clean flat lab test floor."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parents[1]
        self.mjcf_path = mjcf_path or (here / "mjcf" / "stage3_integrated_bird.xml")
        self.specs = load_assembly_specs()
        self.model = mujoco.MjModel.from_xml_path(str(self.mjcf_path))
        self.data = mujoco.MjData(self.model)
        self.dt = float(self.model.opt.timestep)

        def _jids(name: str) -> tuple[int, int]:
            jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name)
            return int(self.model.jnt_qposadr[jid]), int(self.model.jnt_dofadr[jid])

        self.q_root, self.d_root = _jids("root_freejoint")
        self.q_mot_l, self.d_mot_l = _jids("motor_l_joint")
        self.q_mot_r, self.d_mot_r = _jids("motor_r_joint")
        self.q_crk_l, self.d_crk_l = _jids("crank_l_joint")
        self.q_crk_r, self.d_crk_r = _jids("crank_r_joint")
        self.q_rck_l, self.d_rck_l = _jids("rocker_l_joint")
        self.q_rck_r, self.d_rck_r = _jids("rocker_r_joint")
        self.q_bat, _ = _jids("battery_slide_joint")
        self.q_sh_l, _ = _jids("shoulder_sweep_l_joint")
        self.q_sh_r, _ = _jids("shoulder_sweep_r_joint")
        self.q_tw_l, _ = _jids("twist_l_joint")
        self.q_tw_r, _ = _jids("twist_r_joint")
        self.q_al_l, _ = _jids("alula_l_joint")
        self.q_tail_p, _ = _jids("tail_pitch_joint")
        self.q_tail_y, _ = _jids("tail_yaw_joint")
        self.q_tail_r, _ = _jids("tail_roll_joint")
        self.q_tail_s, _ = _jids("tail_t_l3_joint")

        self.id_airframe = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "airframe")
        self.id_rck_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_l")
        self.id_rck_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_r")
        self.id_con_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_l")
        self.id_foot_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "foot_l")
        self.id_foot_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "foot_r")
        self.site_fpv = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SITE, "site_fpv_cam")

        span_names = ["site_elbow_l", "site_wrist_l", "site_elbow_r", "site_wrist_r"]
        for fname, *_ in PRIMARY_SPECS:
            span_names.append(f"site_{fname}_tip_l")
            span_names.append(f"site_{fname}_tip_r")
        self.span_site_ids = [mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SITE, s) for s in span_names]

        self.eta_gb = float(self.specs["gearbox_24_to_1"]["gearbox_efficiency"])
        self.tail_arm = float(self.specs["empennage"]["tail_arm_m"])
        self.motor_l = SunnyskyX2830Motor(self.specs)
        self.motor_r = SunnyskyX2830Motor(self.specs)
        self.aero = UnsteadyOrnithopterAero(self.specs)

        self._phase = "STAND"
        self._air_submode = "AIR_FLAP"
        self._gait_phi = 0.0
        self._walk_blend = 0.0
        self._steer_filt = 0.0
        self._ground_stopping = False
        self._mode_t = 0.0
        self._walk_yaw_ref = 0.0
        self._yaw_hold: float | None = None
        self._pitch_int = 0.0
        self._jump_req = False
        self._perch_req = False
        self._manual_fold_override: float | None = None
        self.reset()

    @property
    def total_mass_kg(self) -> float:
        return float(np.sum(self.model.body_mass))

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.motor_l.reset()
        self.motor_r.reset()

        # Start wings in horizontal level 4-bar crank (+4.66 deg) + full compact Z-fold while standing on floor
        level_5 = (39.590621, -7.917860, 1.649155, -1.243491, -0.398549)
        self.data.qpos[self.q_mot_l:self.q_rck_l + 1] = level_5
        self.data.qpos[self.q_mot_r:self.q_rck_r + 1] = level_5

        for jname, val in [
            ("hip_pitch_l_joint", STAND_HIP_PITCH), ("hip_pitch_r_joint", STAND_HIP_PITCH),
            ("knee_pitch_l_joint", STAND_KNEE_PITCH), ("knee_pitch_r_joint", STAND_KNEE_PITCH),
            ("ankle_pitch_l_joint", STAND_ANKLE_PITCH), ("ankle_pitch_r_joint", STAND_ANKLE_PITCH),
            ("foot_pitch_l_joint", STAND_FOOT_PITCH), ("foot_pitch_r_joint", STAND_FOOT_PITCH),
        ]:
            jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, jname)
            self.data.qpos[int(self.model.jnt_qposadr[jid])] = val

        # Start folded symmetrically on ground (apply equality multipliers on master fold = 1.0 * SH_SWEEP_MAX)
        self._apply_initial_fold_qpos(1.0)

        self.data.ctrl[:] = 0.0
        self.data.ctrl[4] = 1.0  # SlowMo 1.0x
        self.data.ctrl[6] = SH_SWEEP_MAX_RAD
        self.data.ctrl[30] = SH_SWEEP_MAX_RAD
        self.data.ctrl[17] = STAND_HIP_PITCH
        self.data.ctrl[18] = STAND_HIP_PITCH
        self.data.ctrl[19] = STAND_KNEE_PITCH
        self.data.ctrl[20] = STAND_KNEE_PITCH
        self.data.ctrl[21] = STAND_ANKLE_PITCH
        self.data.ctrl[22] = STAND_ANKLE_PITCH
        self.data.ctrl[23] = STAND_FOOT_PITCH
        self.data.ctrl[24] = STAND_FOOT_PITCH

        self._phase = "STAND"
        self._air_submode = "AIR_FLAP"
        self._gait_phi = 0.0
        self._walk_blend = 0.0
        self._steer_filt = 0.0
        self._ground_stopping = False
        self._mode_t = 0.0
        self._walk_yaw_ref = 0.0
        self._yaw_hold = None
        self._pitch_int = 0.0
        self._jump_req = False
        self._perch_req = False
        self._manual_fold_override = None
        mujoco.mj_forward(self.model, self.data)

    def _apply_initial_fold_qpos(self, fold_frac: float) -> None:
        q_sh = fold_frac * SH_SWEEP_MAX_RAD
        for side in ("l", "r"):
            for jn, val in [
                (f"shoulder_sweep_{side}_joint", q_sh),
                (f"elbow_fold_{side}_joint", fold_frac * math.radians(160.0)),
                (f"wrist_fold_{side}_joint", fold_frac * math.radians(166.0)),
                (f"fold_horn_{side}_joint", fold_frac * math.radians(140.0)),
            ]:
                jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, jn)
                self.data.qpos[int(self.model.jnt_qposadr[jid])] = val
            for fname, _, _, _, _, _, deg_o, deg_f, _ in TERTIAL_SPECS + SECONDARY_SPECS + PRIMARY_SPECS:
                jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, f"{fname}_{side}_joint")
                self.data.qpos[int(self.model.jnt_qposadr[jid])] = fold_frac * math.radians(deg_f - deg_o)

    def trigger_jump(self) -> None:
        self._jump_req = True
        self._perch_req = False

    def set_perch_request(self, active: bool) -> None:
        self._perch_req = bool(active)

    def set_manual_fold(self, ratio: float | None) -> None:
        self._manual_fold_override = None if ratio is None else max(0.0, min(1.0, float(ratio)))

    def _wingspan_m(self) -> float:
        r_y = self.data.xmat[self.id_airframe].reshape(3, 3)[:, 1]
        projs = [float(np.dot(self.data.site_xpos[sid], r_y)) for sid in self.span_site_ids]
        return max(projs) - min(projs)

    @staticmethod
    def _solve_2link_ik(x_target: float, z_drop: float, pitch_comp: float) -> tuple[float, float, float]:
        r = max(0.055, min(L1_FEMUR + L2_TIBIA - 0.006, math.hypot(x_target, z_drop)))
        ck = max(-1.0, min(1.0, (r * r - L1_FEMUR * L1_FEMUR - L2_TIBIA * L2_TIBIA) / (2.0 * L1_FEMUR * L2_TIBIA)))
        k_ang = math.acos(ck)
        h_ang = math.atan2(x_target, z_drop) + math.atan2(L2_TIBIA * math.sin(k_ang), L1_FEMUR + L2_TIBIA * ck)
        ank_ang = 0.05 + (k_ang - h_ang) + pitch_comp
        return h_ang, k_ang, ank_ang

    def step(
        self,
        cmd_throttle: float | None = None,
        cmd_turn: float | None = None,
        cmd_pitch: float | None = None,
        tunnel_wind_mps: float | None = None,
        fold_override: float | None = None,
    ) -> Stage3Telemetry:
        if cmd_throttle is not None:
            self.data.ctrl[0] = max(0.0, min(1.0, float(cmd_throttle)))
        if cmd_turn is not None:
            self.data.ctrl[1] = max(-1.0, min(1.0, float(cmd_turn)))
        if cmd_pitch is not None:
            self.data.ctrl[2] = max(-1.0, min(1.0, float(cmd_pitch)))
        if tunnel_wind_mps is not None:
            self.data.ctrl[3] = max(0.0, min(12.0, float(tunnel_wind_mps)))
        if fold_override is not None:
            self._manual_fold_override = max(0.0, min(1.0, float(fold_override)))

        thr_cmd = float(self.data.ctrl[0])
        steer_cmd = float(self.data.ctrl[1])
        pitch_cmd = float(self.data.ctrl[2])
        v_wind_x = float(self.data.ctrl[3])

        pos_w = self.data.xpos[self.id_airframe].copy()
        vel_w = self.data.qvel[self.d_root:self.d_root + 3].copy()
        # Note: MuJoCo freejoint rotational qvel[3:6] is ALREADY in body-local frame (p, q, r)!
        omega_body = self.data.qvel[self.d_root + 3:self.d_root + 6].copy()
        r_body = self.data.xmat[self.id_airframe].reshape(3, 3)
        roll, pitch_up, yaw = _quat_to_euler_xyz(self.data.xquat[self.id_airframe])
        vel_body = r_body.T @ vel_w
        roll_rate = float(omega_body[0])
        pitch_rate = float(omega_body[1])  # +q = nose down

        fl_pos = self.data.xpos[self.id_foot_l]
        fr_pos = self.data.xpos[self.id_foot_r]
        foot_l_z = max(0.0, float(fl_pos[2]) - 0.0085)
        foot_r_z = max(0.0, float(fr_pos[2]) - 0.0085)
        min_foot_z = min(foot_l_z, foot_r_z)
        on_ground = min_foot_z < 0.025 and float(pos_w[2]) < 0.42

        # Optional Lab Airflow aligns smoothly along bird yaw heading so turning Left/Right curves naturally across arena
        if v_wind_x > 0.01:
            wind_w = np.array([-v_wind_x * math.cos(yaw), -v_wind_x * math.sin(yaw), 0.0], dtype=float)
        else:
            wind_w = np.zeros(3, dtype=float)
        vel_air_w = vel_w - wind_w
        airspeed = float(np.linalg.norm(vel_air_w))
        vel_air_body = r_body.T @ vel_air_w

        # State transitions (with smooth foot-touchdown envelope so release/restart never snaps mid-swing!)
        if self._phase in ("STAND", "WALK"):
            if self._jump_req and on_ground:
                self._phase = "CROUCH_PRELOAD"
                self._mode_t = 0.0
                self._walk_blend = 0.0
                self._ground_stopping = False
                self._jump_req = False
            elif thr_cmd >= 0.04:
                if self._phase == "STAND":
                    if self._walk_blend < 0.05:
                        self._gait_phi = 0.0
                        self._walk_yaw_ref = yaw
                    self._mode_t = 0.0
                self._ground_stopping = False
                self._phase = "WALK"
            elif self._phase == "WALK":
                self._ground_stopping = True
                # Keep stepping smoothly down into neutral double-support before settling to STAND!
                s_now = math.sin(self._gait_phi)
                feet_planted = abs(s_now) < 0.25 and self._walk_blend < 0.08
                if feet_planted:
                    self._phase = "STAND"
                    self._walk_blend = 0.0
                    self._ground_stopping = False
            else:
                self._phase = "STAND"
                self._walk_blend = max(0.0, self._walk_blend - 4.0 * self.dt)
                self._ground_stopping = False
        elif self._phase == "CROUCH_PRELOAD":
            self._mode_t += self.dt
            if self._mode_t >= 0.16:
                self._phase = "CATAPULT_LAUNCH"
                self._mode_t = 0.0
        elif self._phase == "CATAPULT_LAUNCH":
            self._mode_t += self.dt
            if (min_foot_z > 0.045 and self._mode_t > 0.12) or self._mode_t >= 0.24:
                self._phase = "AIR_FLIGHT"
                self._yaw_hold = yaw
                self._pitch_int = 0.0
                self._mode_t = 0.0
        elif self._phase == "AIR_FLIGHT":
            self._mode_t += self.dt
            if on_ground and self._mode_t > 0.30 and (self._perch_req or (airspeed < 4.5 and thr_cmd < 0.20)):
                self._phase = "WALK" if (thr_cmd >= 0.05 and not self._perch_req) else "STAND"
                self._gait_phi = 0.0
                self._mode_t = 0.0

        # ==============================================================================
        # JOINT TARGET COMPUTATION (ZERO FAKE FORCES ON GROUND WALK / JUMP!)
        # ==============================================================================
        p_feet_mid_w = 0.5 * (fl_pos + fr_pos)
        pitch_bal = +0.62 * pitch_up - 0.14 * pitch_rate

        def _lat_ctrl(p_sup_w: np.ndarray, y_off: float) -> float:
            rel_b = r_body.T @ (pos_w - p_sup_w)
            y_err = float(rel_b[1]) - y_off
            return max(-0.28, min(0.28, +2.6 * y_err + 0.55 * float(vel_body[1]) - 0.36 * roll - 0.14 * roll_rate))

        abd_l = abd_r = 0.0
        hip_yaw_l = hip_yaw_r = 0.0
        hip_l = hip_r = STAND_HIP_PITCH
        knee_l = knee_r = STAND_KNEE_PITCH
        ank_l = ank_r = STAND_ANKLE_PITCH
        foot_l = foot_r = STAND_FOOT_PITCH
        toe_cmd = 0.0

        mot_gov_thr = 0.0
        roll_diff_cmd = 0.0
        cg_slide_cmd = 0.008  # Slight forward bias keeps folded-wing CoM dead centered over feet!
        fold_target_frac = 1.0  # Ground tucked 0.37m by default
        tw_l_cmd = tw_r_cmd = 0.0
        alula_cmd = 0.0
        tail_p_cmd = 0.02
        tail_y_cmd = 0.0
        tail_r_cmd = 0.0
        tail_s_cmd = 0.14

        if self._phase == "STAND":
            u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
            abd_l = max(-0.28, min(0.28, -0.05 + u_lat))
            abd_r = max(-0.28, min(0.28, +0.05 + u_lat))
            x_stand_cp = max(-0.018, min(0.018, +0.045 * float(vel_body[0])))
            hip_l, knee_l, ank_l = self._solve_2link_ik(-0.005 + x_stand_cp + 0.035 * pitch_bal, 0.135, 0.70 * pitch_bal)
            hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
            foot_l = foot_r = -0.05 + 0.75 * pitch_bal
            toe_cmd = 0.85 if self._perch_req else 0.0
            fold_target_frac = 1.0
            # Active mechanical tail counterbalance even while standing on two legs
            tail_p_cmd = max(-0.52, min(0.52, +0.16 + 2.4 * pitch_up - 0.85 * pitch_rate))
            tail_r_cmd = max(-0.58, min(0.58, -1.8 * roll - 0.45 * roll_rate))
            tail_y_cmd = max(-0.42, min(0.42, -0.55 * float(omega_body[2])))
            tail_s_cmd = max(0.08, min(0.50, 0.12 + 0.35 * abs(roll) + 0.40 * abs(pitch_up)))

        elif self._phase == "WALK":
            self._mode_t += self.dt
            if self._ground_stopping:
                self._walk_blend = max(0.0, self._walk_blend - 3.2 * self.dt)
            else:
                self._walk_blend = min(1.0, self._walk_blend + 2.8 * self.dt)
                if abs(steer_cmd) > 0.04:
                    self._walk_yaw_ref = yaw

            gait_hz = 1.85 + 0.30 * min(1.0, thr_cmd)
            self._gait_phi = (self._gait_phi + 2.0 * math.pi * gait_hz * self.dt) % (2.0 * math.pi)
            ramp = self._walk_blend

            s_ph = math.sin(self._gait_phi)
            sw_l_raw = max(0.0, (s_ph - 0.24) / 0.76)
            sw_r_raw = max(0.0, (-s_ph - 0.24) / 0.76)
            w_st_l = 1.0 - min(1.0, 2.5 * sw_l_raw)
            w_st_r = 1.0 - min(1.0, 2.5 * sw_r_raw)
            w_tot = max(0.01, w_st_l + w_st_r)
            p_sup_w = (w_st_l * fl_pos + w_st_r * fr_pos) / w_tot

            # Smooth 5.0/s turn slew + roll-centering COP assist lets Left<->Right reversals level out briskly!
            self._steer_filt += max(-5.0 * self.dt, min(5.0 * self.dt, steer_cmd - self._steer_filt))
            reversing_turn = abs(steer_cmd - self._steer_filt) > 0.35
            yaw_err = math.atan2(math.sin(yaw - self._walk_yaw_ref), math.cos(yaw - self._walk_yaw_ref))
            if abs(steer_cmd) > 0.04 or abs(self._steer_filt) > 0.04:
                self._walk_yaw_ref = yaw
                turn_cmd = 0.55 * self._steer_filt
            else:
                turn_cmd = max(-0.75, min(0.75, +4.2 * yaw_err + 0.85 * float(omega_body[2])))

            # Velocity capture & sag-tilt safety cap prevents forward speed runaways
            v_fwd_tgt = 0.21 * thr_cmd * ramp * (0.60 if reversing_turn else 1.0)
            vx_err = float(vel_body[0]) - v_fwd_tgt
            x_cp = max(-0.022, min(0.022, +0.065 * vx_err))
            tilt_mag = max(abs(roll), abs(pitch_up))
            stride_base = (0.029 + 0.009 * min(1.0, thr_cmd)) * ramp * (0.60 if reversing_turn else 1.0)
            if float(vel_body[0]) > 0.25:
                stride_base *= max(0.32, 1.0 - 1.5 * (float(vel_body[0]) - 0.25))
            if tilt_mag > 0.16:
                stride_base *= 0.65

            inward_bias = 0.072 * ramp
            y_cop_shift = (-0.014 * s_ph - 0.007 * self._steer_filt) * ramp
            u_lat = _lat_ctrl(p_sup_w, y_cop_shift)

            # Symmetric stride keeps foot placement clean; smooth hip_yaw steers reliably both Left and Right!
            stride_l = stride_base * max(0.90, min(1.10, 1.0 + 0.06 * turn_cmd))
            stride_r = stride_base * max(0.90, min(1.10, 1.0 - 0.06 * turn_cmd))
            hip_yaw_l = max(-0.14, min(0.14, (+0.16 * w_st_l - 0.15 * sw_l_raw) * turn_cmd * ramp))
            hip_yaw_r = max(-0.14, min(0.14, (+0.16 * w_st_r - 0.15 * sw_r_raw) * turn_cmd * ramp))

            def _leg_traj(phi: float, stride: float) -> tuple[float, float, float, float, float]:
                sw = max(0.0, (math.sin(phi) - 0.24) / 0.76)
                lift = 0.022 * (sw ** 0.72) * max(0.85, ramp)
                x_t = -0.005 + x_cp - stride * math.cos(phi) + 0.038 * pitch_bal
                z_drop = 0.132 - lift
                h_a, k_a, an_a = self._solve_2link_ik(x_t, z_drop, 0.68 * pitch_bal)
                ft_a = -0.05 + 0.75 * pitch_bal + 0.24 * sw
                return h_a, k_a, an_a, ft_a, sw

            hip_l, knee_l, ank_l, foot_l, sw_l = _leg_traj(self._gait_phi, stride_l)
            hip_r, knee_r, ank_r, foot_r, sw_r = _leg_traj(self._gait_phi + math.pi, stride_r)
            capt = max(-0.22, min(0.22, +0.52 * float(vel_body[1]) - 0.34 * roll))
            abd_l = max(-0.28, min(0.28, w_st_l * (-inward_bias + u_lat) + (1.0 - w_st_l) * (-inward_bias + 0.04 + capt)))
            abd_r = max(-0.28, min(0.28, w_st_r * (+inward_bias + u_lat) + (1.0 - w_st_r) * (+inward_bias - 0.04 + capt)))
            fold_target_frac = 1.0
            # Active ground tail counterbalance for pitch, roll, stride counter-yaw, and sharp turns!
            tail_p_cmd = max(-0.52, min(0.52, +0.20 + 2.6 * pitch_up - 0.85 * pitch_rate))
            tail_r_cmd = max(-0.58, min(0.58, -1.9 * roll - 0.50 * roll_rate + 0.35 * turn_cmd))
            tail_y_cmd = max(-0.42, min(0.42, +0.40 * turn_cmd - 0.32 * s_ph * ramp - 0.55 * float(omega_body[2])))
            tail_s_cmd = max(0.08, min(0.52, 0.14 + 0.35 * abs(roll) + 0.40 * abs(pitch_up) + 0.28 * abs(steer_cmd)))

        elif self._phase == "CROUCH_PRELOAD":
            u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
            abd_l = abd_r = u_lat
            hip_l = hip_r = 1.28
            knee_l = knee_r = 2.12
            ank_l = ank_r = 1.05
            foot_l = foot_r = -0.18
            fold_target_frac = 0.65

        elif self._phase == "CATAPULT_LAUNCH":
            # Pure foot push-off catapult + spread wings open to natural curved flight pose!
            hip_l = hip_r = -0.16
            knee_l = knee_r = 0.14
            ank_l = ank_r = -0.28
            foot_l = foot_r = +0.24
            toe_cmd = 0.20
            fold_target_frac = 0.10
            mot_gov_thr = 0.90 if airspeed > 3.5 else 0.75

        elif self._phase == "AIR_FLIGHT":
            vz = float(vel_w[2])
            if self._perch_req or (foot_l_z < 0.22 and vz < -0.6 and thr_cmd < 0.55 and pitch_cmd >= -0.25):
                self._air_submode = "AIR_FLARE"
                # Reach talons forward cleanly to meet ground landing shock
                hip_l = hip_r = 0.78
                knee_l = knee_r = 1.24
                ank_l = ank_r = 0.52
                foot_l = foot_r = -0.06
                toe_cmd = 0.35
                fold_target_frac = 0.06
                alula_cmd = 0.42
                tail_s_cmd = 0.45
                tail_p_cmd = 0.35
                mot_gov_thr = 0.65
            else:
                # Aerodynamic belly tuck in flight
                hip_l = hip_r = -0.35
                knee_l = knee_r = 2.25
                ank_l = ank_r = 1.65
                foot_l = foot_r = -0.55
                toe_cmd = 0.95

                if pitch_cmd < -0.25:
                    self._air_submode = "AIR_SWOOP"
                    mot_gov_thr = 0.0
                    fold_target_frac = max(0.32, min(0.52, 0.32 + 0.20 * (-pitch_cmd)))
                    alula_cmd = 0.0
                    tail_s_cmd = 0.08 + 0.18 * abs(steer_cmd)
                elif thr_cmd < 0.15 and pitch_cmd <= 0.10 and airspeed >= 6.8:
                    self._air_submode = "AIR_SOAR"
                    mot_gov_thr = 0.0
                    # Natural curved raptor soar pose (~12% elbow/wrist crank, NOT ruler-flat 0%!)
                    fold_target_frac = 0.12 + 0.14 * abs(steer_cmd)
                    alula_cmd = 0.08
                    tail_s_cmd = 0.18 + 0.24 * abs(steer_cmd)
                else:
                    self._air_submode = "AIR_FLAP"
                    # Holding [8] Climb automatically speeds wing flap up to ~3.8..4.3 Hz!
                    climb_thr = (0.76 + 0.24 * pitch_cmd) if pitch_cmd > 0.10 else 0.0
                    base_flap = max(0.55, thr_cmd) if (airspeed > 4.0 or v_wind_x > 4.0) else thr_cmd
                    mot_gov_thr = max(base_flap, climb_thr)
                    fdot_cur = abs(float(self.data.qvel[self.d_rck_l]))
                    # Gentle RoboFalcon-inspired upstroke fold cuts drag on recovery stroke!
                    fold_target_frac = 0.08 + (min(0.16, 0.03 * fdot_cur) if fdot_cur > 0.4 else 0.0)
                    alula_cmd = 0.36 if (airspeed < 7.8 or pitch_cmd > 0.10) else 0.10
                    tail_s_cmd = 0.24 + 0.22 * max(0.0, pitch_cmd)

                # Coordinated Attitude Steering (Lead with Bank + Tail Roll/Fan; gentle tail_yaw eliminates adverse shove!)
                if abs(steer_cmd) > 0.04:
                    self._yaw_hold = yaw
                elif self._yaw_hold is None:
                    self._yaw_hold = yaw
                yaw_hold_err = math.atan2(math.sin(yaw - self._yaw_hold), math.cos(yaw - self._yaw_hold))
                # Right steer (+0.85) -> +roll bank right (right wing down -> tilts lift right!)
                bank_tgt = (+0.44 * steer_cmd) if abs(steer_cmd) > 0.04 else max(-0.22, min(0.22, +0.55 * yaw_hold_err))
                roll_ctrl = max(-1.0, min(1.0, 2.5 * (bank_tgt - roll) - 0.85 * roll_rate))
                roll_diff_cmd = 0.15 * roll_ctrl
                tail_y_cmd = +0.16 * steer_cmd if abs(steer_cmd) > 0.04 else max(-0.28, min(0.28, +0.55 * yaw_hold_err + 0.35 * float(omega_body[2])))
                tail_r_cmd = max(-0.58, min(0.58, +0.82 * bank_tgt + 0.35 * steer_cmd - 0.12 * roll_rate))
                tail_s_cmd = max(tail_s_cmd, min(0.55, 0.18 + 0.36 * abs(steer_cmd) + 0.25 * max(0.0, pitch_cmd)))

                turn_pitch_comp = +0.24 * min(0.55, abs(roll))
                if self._air_submode == "AIR_SWOOP":
                    base_pitch = -0.11 + 0.10 * pitch_cmd
                    if pos_w[2] < 0.55:
                        pullup = max(0.0, (0.55 - float(pos_w[2])) / 0.25)
                        base_pitch = max(base_pitch, -0.06 + 0.12 * pullup)
                else:
                    base_pitch = 0.05 + 0.26 * pitch_cmd + turn_pitch_comp
                pitch_err = base_pitch - pitch_up - 0.02 * vz
                self._pitch_int = max(-0.6, min(0.6, self._pitch_int + pitch_err * self.dt))
                p_eff = max(-1.0, min(1.0, 3.4 * pitch_err + 3.0 * self._pitch_int + 0.50 * pitch_rate))
                tail_p_cmd = max(-0.45, min(0.45, 0.40 * p_eff))
                cg_slide_cmd = max(-0.014, min(0.014, -0.014 * p_eff))
                sym_tw = max(-0.18, min(0.18, 0.08 * p_eff + 0.04))
                roll_tw = max(-0.14, min(0.14, 0.16 * roll_ctrl))
                tw_l_cmd = max(-0.22, min(0.22, sym_tw + roll_tw))
                tw_r_cmd = max(-0.22, min(0.22, sym_tw - roll_tw))

        if self._manual_fold_override is not None:
            fold_target_frac = self._manual_fold_override

        # Write servo actuator targets (5..30)
        self.data.ctrl[5] = cg_slide_cmd
        self.data.ctrl[6] = fold_target_frac * SH_SWEEP_MAX_RAD
        self.data.ctrl[30] = fold_target_frac * SH_SWEEP_MAX_RAD
        self.data.ctrl[7] = tw_l_cmd
        self.data.ctrl[8] = tw_r_cmd
        self.data.ctrl[9] = alula_cmd
        self.data.ctrl[10] = tail_p_cmd
        self.data.ctrl[11] = tail_y_cmd
        self.data.ctrl[12] = tail_s_cmd
        self.data.ctrl[13] = max(-0.50, min(0.50, -0.75 * pitch_up))
        self.data.ctrl[14] = max(-0.45, min(0.45, -0.75 * roll))
        self.data.ctrl[15] = abd_l
        self.data.ctrl[16] = abd_r
        self.data.ctrl[17] = hip_l
        self.data.ctrl[18] = hip_r
        self.data.ctrl[19] = knee_l
        self.data.ctrl[20] = knee_r
        self.data.ctrl[21] = ank_l
        self.data.ctrl[22] = ank_r
        self.data.ctrl[23] = foot_l
        self.data.ctrl[24] = foot_r
        self.data.ctrl[25] = toe_cmd
        self.data.ctrl[26] = toe_cmd
        self.data.ctrl[27] = hip_yaw_l
        self.data.ctrl[28] = hip_yaw_r
        self.data.ctrl[29] = tail_r_cmd

        # Dual X2830 flapping drive + aero forces
        wm_l = float(self.data.qvel[self.d_mot_l])
        wm_r = float(self.data.qvel[self.d_mot_r])
        wc_l = float(self.data.qvel[self.d_crk_l])
        flap_hz = abs(wc_l) / (2.0 * math.pi)
        crk_l = float(self.data.qpos[self.q_crk_l])
        crk_r = float(self.data.qpos[self.q_crk_r])

        brake_l = brake_r = 0.0
        if mot_gov_thr < 0.02:
            thr_l = thr_r = 0.0
            crk_tgt = 1.65  # Gentle +5 deg level soaring crank
            err_l = math.atan2(math.sin(crk_tgt - crk_l), math.cos(crk_tgt - crk_l))
            err_r = math.atan2(math.sin(crk_tgt - crk_r), math.cos(crk_tgt - crk_r))
            brake_l = max(-0.14, min(0.14, 0.060 * err_l - 0.0020 * wm_l))
            brake_r = max(-0.14, min(0.14, 0.060 * err_r - 0.0020 * wm_r))
        else:
            err_sync = math.atan2(math.sin(crk_l - crk_r), math.cos(crk_l - crk_r))
            pll = max(-0.08, min(0.08, 0.14 * err_sync)) if abs(roll_diff_cmd) < 0.02 else 0.0
            hz_cmd = 1.20 + (4.30 - 1.20) * ((mot_gov_thr - 0.02) / 0.98)
            om_l = 24.0 * 2.0 * math.pi * max(0.5, hz_cmd * (1.0 + 0.45 * roll_diff_cmd))
            om_r = 24.0 * 2.0 * math.pi * max(0.5, hz_cmd * (1.0 - 0.45 * roll_diff_cmd))
            v_est = max(9.5, self.motor_l.last.bus_voltage_v)
            thr_l = max(0.02, min(1.0, (om_l * self.motor_l.ke) / v_est + 0.0022 * (om_l - wm_l) - pll))
            thr_r = max(0.02, min(1.0, (om_r * self.motor_r.ke) / v_est + 0.0022 * (om_r - wm_r) + pll))

        flap_l = math.radians(27.5) + float(self.data.qpos[self.q_rck_l])
        flap_r = math.radians(27.5) + float(self.data.qpos[self.q_rck_r])
        fold_frac_l_now = max(0.0, min(1.0, float(self.data.qpos[self.q_sh_l]) / SH_SWEEP_MAX_RAD))
        fold_frac_r_now = max(0.0, min(1.0, float(self.data.qpos[self.q_sh_r]) / SH_SWEEP_MAX_RAD))

        ao = self.aero.compute(
            vel_air_body=vel_air_body,
            omega_body=omega_body,
            flap_l=flap_l,
            flap_dot_l=float(self.data.qvel[self.d_rck_l]),
            flap_ddot_l=float(self.data.qacc[self.d_rck_l]),
            flap_r=flap_r,
            flap_dot_r=float(self.data.qvel[self.d_rck_r]),
            flap_ddot_r=float(self.data.qacc[self.d_rck_r]),
            flap_freq_hz=flap_hz,
            fold_frac=fold_frac_l_now,
            fold_frac_r=fold_frac_r_now,
            twist_bias_rad=0.5 * (float(self.data.qpos[self.q_tw_l]) + float(self.data.qpos[self.q_tw_r])),
            feather_splay=0.80,
            alula_deploy=max(0.0, float(self.data.qpos[self.q_al_l]) / 0.44),
            tail_pitch_rad=float(self.data.qpos[self.q_tail_p]),
            tail_yaw_rad=float(self.data.qpos[self.q_tail_y]),
            tail_spread=max(0.0, min(1.0, float(self.data.qpos[self.q_tail_s]) / 0.40)),
            cg_slide_m=float(self.data.qpos[self.q_bat]),
            altitude_agl_m=max(0.0, float(pos_w[2])),
            rho=1.225,
            roll_twist_rad=0.5 * (float(self.data.qpos[self.q_tw_l]) - float(self.data.qpos[self.q_tw_r])),
            tail_roll_rad=float(self.data.qpos[self.q_tail_r]),
        )

        i_pack = self.motor_l.last.bus_current_a + self.motor_r.last.bus_current_a
        v_pack = max(8.5, self.motor_l.v_oc - i_pack * self.motor_l.r_int)
        tel_l = self.motor_l.step(thr_l, wm_l, external_load_nm=abs(float(ao.wing_torque_l_nm)) / 24.0, dt=self.dt, v_oc_override=v_pack)
        tel_r = self.motor_r.step(thr_r, wm_r, external_load_nm=abs(float(ao.wing_torque_r_nm)) / 24.0, dt=self.dt, v_oc_override=v_pack)

        gb_drag_l = -((1.0 - self.eta_gb) * abs(tel_l.torque_net_nm) + 2.5e-6 * wm_l) * math.tanh(wm_l / 15.0)
        gb_drag_r = -((1.0 - self.eta_gb) * abs(tel_r.torque_net_nm) + 2.5e-6 * wm_r) * math.tanh(wm_r / 15.0)

        self.data.qfrc_applied[:] = 0.0
        self.data.qfrc_applied[self.d_mot_l] = tel_l.torque_net_nm + gb_drag_l + brake_l
        self.data.qfrc_applied[self.d_mot_r] = tel_r.torque_net_nm + gb_drag_r + brake_r

        # Strictly ZERO aerodynamic force applied during pure ground walking/standing!
        if self._phase in ("CATAPULT_LAUNCH", "AIR_FLIGHT") and (not on_ground or airspeed > 4.0):
            zeros3 = np.zeros(3, dtype=float)
            if ao.force_wing_l_body_n is not None and ao.torque_wing_l_hinge_nm is not None:
                mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_wing_l_body_n, r_body @ ao.torque_wing_l_hinge_nm, self.data.xpos[self.id_rck_l], self.id_rck_l, self.data.qfrc_applied)
            if ao.force_wing_r_body_n is not None and ao.torque_wing_r_hinge_nm is not None:
                mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_wing_r_body_n, r_body @ ao.torque_wing_r_hinge_nm, self.data.xpos[self.id_rck_r], self.id_rck_r, self.data.qfrc_applied)
            com_w = self.data.xipos[self.id_airframe]
            if ao.force_fuse_body_n is not None:
                mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_fuse_body_n, zeros3, com_w, self.id_airframe, self.data.qfrc_applied)
            if ao.force_tail_body_n is not None and ao.torque_tail_pivot_nm is not None:
                ft_w = r_body @ ao.force_tail_body_n
                mt_b = np.array([
                    float(ao.torque_tail_pivot_nm[0]),
                    self.tail_arm * float(ao.force_tail_body_n[2]),
                    -self.tail_arm * float(ao.force_tail_body_n[1]),
                ], dtype=float)
                mujoco.mj_applyFT(self.model, self.data, ft_w, r_body @ mt_b, com_w, self.id_airframe, self.data.qfrc_applied)

        mujoco.mj_step(self.model, self.data)
        self.data.qfrc_applied[:] = 0.0

        p_con = self.data.xpos[self.id_con_l] + self.data.xmat[self.id_con_l].reshape(3, 3) @ np.array([0.0, 0.0, 0.065000])
        p_rck = self.data.xpos[self.id_rck_l] + self.data.xmat[self.id_rck_l].reshape(3, 3) @ np.array([0.0, -0.039916, -0.020779])
        pin_err_mm = float(np.linalg.norm(p_con - p_rck)) * 1e3

        pos_now = self.data.xpos[self.id_airframe].copy()
        vel_now = self.data.qvel[self.d_root:self.d_root + 3].copy()
        r_now, p_now, y_now = _quat_to_euler_xyz(self.data.xquat[self.id_airframe])
        flz = max(0.0, float(self.data.xpos[self.id_foot_l][2]) - 0.0085)
        frz = max(0.0, float(self.data.xpos[self.id_foot_r][2]) - 0.0085)
        label = self._air_submode if self._phase == "AIR_FLIGHT" else self._phase

        return Stage3Telemetry(
            mode=label,
            motor_l=tel_l,
            motor_r=tel_r,
            aero=ao,
            pos_world=pos_now,
            vel_world=vel_now,
            airspeed_mps=airspeed,
            altitude_m=float(pos_now[2]),
            foot_clearance_m=min(flz, frz),
            roll_deg=math.degrees(r_now),
            pitch_deg=math.degrees(p_now),
            yaw_deg=math.degrees(y_now),
            flap_hz=flap_hz,
            fold_pct=100.0 * max(0.0, min(1.0, float(self.data.qpos[self.q_sh_l]) / SH_SWEEP_MAX_RAD)),
            wingspan_m=self._wingspan_m(),
            battery_slide_mm=float(self.data.qpos[self.q_bat]) * 1e3,
            pin_err_mm=pin_err_mm,
        )
