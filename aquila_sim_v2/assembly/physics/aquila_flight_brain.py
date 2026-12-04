"""
Milestone 3 Unified Autonomous & Piloted Bird Simulator (2000 Hz MuJoCo):
Combines:
  - Free 6-DOF airframe (0.950 kg exact) on 26 m Alpine Hills + Runway heightfield
  - Dual Sunnysky X2830-1000KV motors + closed-loop ESC governor (0.8..4.5 Hz)
  - 24:1 involute gears + closed-loop 4-bar linkages + sliding 145 g 3S LiPo
  - 24-strip DeLaurier/FlapSim unsteady aerodynamics via mj_applyFT
  - EPFL RAVEN ground walking/hopping -> crouch/jump launch -> leg retraction -> landing perch
  - Body-attached 3-DOF raptor fan tail + 2-DOF horizon-stabilized head gimbal
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from aquila_sim_v2.core.aerodynamics import AeroOutput, UnsteadyOrnithopterAero
from aquila_sim_v2.core.environment import EnvironmentModel
from ..step01_motor.motor_model import MotorTelemetry, SunnyskyX2830Motor, load_assembly_specs


def _quat_to_euler_xyz(q: np.ndarray) -> tuple[float, float, float]:
    """Return (roll, pitch_nose_up, yaw) in radians for MuJoCo body quaternion [w, x, y, z]."""
    w, x, y, z = float(q[0]), float(q[1]), float(q[2]), float(q[3])
    sinr = 2.0 * (w * x + y * z)
    cosr = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr, cosr)

    sinp = max(-1.0, min(1.0, 2.0 * (w * y - z * x)))
    # +Y body axis rotation pitches nose (+X) DOWN; return +pitch = Nose UP
    pitch_up = -math.asin(sinp)

    siny = 2.0 * (w * z + x * y)
    cosy = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(siny, cosy)
    return roll, pitch_up, yaw


@dataclass
class FullBirdTelemetry:
    mode: str
    motor_l: MotorTelemetry
    motor_r: MotorTelemetry
    aero: AeroOutput
    pos_world: np.ndarray
    vel_world: np.ndarray
    airspeed_mps: float
    altitude_agl_m: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    flap_hz: float
    battery_slide_mm: float
    leg_retract_frac: float
    pin_err_mm: float


class AquilaFullSimulator:
    """Runs complete walking, jumping takeoff, flapping flight, gliding, and perching in MuJoCo."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parents[1]
        self.mjcf_path = mjcf_path or (here / "mjcf" / "aquila_m3_full.xml")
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
        self.q_fold_l, _ = _jids("wrist_fold_l_joint")
        self.q_twist_l, _ = _jids("twist_l_joint")
        self.q_twist_r, _ = _jids("twist_r_joint")
        self.q_alula_l, _ = _jids("alula_l_joint")
        self.q_tail_p, _ = _jids("tail_pitch_joint")
        self.q_tail_y, _ = _jids("tail_yaw_joint")
        self.q_tail_s, _ = _jids("tail_spread_l_joint")
        self.q_hip_l, _ = _jids("hip_l_joint")

        self.id_airframe = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "airframe")
        self.id_rck_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_l")
        self.id_rck_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_r")
        self.id_con_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_l")
        self.id_foot_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "foot_l")
        self.id_foot_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "foot_r")

        self.eta_gb = float(self.specs["gearbox_24_to_1"]["gearbox_efficiency"])
        self.tail_arm = float(self.specs["empennage"]["tail_arm_m"])
        self.motor_l = SunnyskyX2830Motor(self.specs)
        self.motor_r = SunnyskyX2830Motor(self.specs)
        self.aero = UnsteadyOrnithopterAero(self.specs)
        self.env = EnvironmentModel(cliff_world=True)
        self.reset()

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.motor_l.reset()
        self.motor_r.reset()
        self.env = EnvironmentModel(cliff_world=True)

        # Start perched upright on Z-bent RAVEN legs directly on Alpine cliff overlook (X=+1.2 m, Z=36.0 m)
        for jname, val in [
            ("hip_l_joint", 0.56), ("knee_l_joint", 0.94), ("ankle_l_joint", -0.38),
            ("hip_r_joint", 0.56), ("knee_r_joint", 0.94), ("ankle_r_joint", -0.38),
        ]:
            q_adr, _ = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, jname), 0
            self.data.qpos[int(self.model.jnt_qposadr[q_adr])] = val

        self.data.ctrl[:] = 0.0
        self.data.ctrl[4] = 1.0    # SlowMo = 1.0x real-time
        self.data.ctrl[15] = 0.56  # Hip_L
        self.data.ctrl[16] = 0.94  # Knee_L
        self.data.ctrl[17] = -0.38 # Ankle_L
        self.data.ctrl[18] = 0.56  # Hip_R
        self.data.ctrl[19] = 0.94  # Knee_R
        self.data.ctrl[20] = -0.38 # Ankle_R

        self._phase = "STAND_IDLE"
        self._air_submode = "AIR_FLAP"
        self._soar_latch = False
        self._yaw_hold: float | None = None
        self._walk_phi = 0.0
        self._walk_t = 0.0
        self._launch_t = 0.0
        self._leg_retract = 0.0
        self._pitch_int = 0.0
        self._perch_req = False
        mujoco.mj_forward(self.model, self.data)

    @property
    def total_mass_kg(self) -> float:
        return float(np.sum(self.model.body_mass))

    def set_perch_request(self, active: bool) -> None:
        self._perch_req = bool(active)

    def step(
        self,
        fwd_throttle: float | None = None,
        turn_roll: float | None = None,
        climb_pitch: float | None = None,
        jump_launch: float | None = None,
        perch_req: bool | None = None,
    ) -> FullBirdTelemetry:
        if fwd_throttle is not None:
            self.data.ctrl[0] = fwd_throttle
        if turn_roll is not None:
            self.data.ctrl[1] = turn_roll
        if climb_pitch is not None:
            self.data.ctrl[2] = climb_pitch
        if jump_launch is not None:
            self.data.ctrl[3] = jump_launch
        if perch_req is not None:
            self._perch_req = bool(perch_req)

        thr_cmd = max(0.0, min(1.0, float(self.data.ctrl[0])))
        turn_cmd = max(-1.0, min(1.0, float(self.data.ctrl[1])))
        pitch_cmd = max(-1.0, min(1.0, float(self.data.ctrl[2])))
        jump_cmd = float(self.data.ctrl[3]) > 0.5

        pos_w = self.data.xpos[self.id_airframe].copy()
        vel_w = self.data.qvel[self.d_root : self.d_root + 3].copy()
        omega_w = self.data.qvel[self.d_root + 3 : self.d_root + 6].copy()
        r_body = self.data.xmat[self.id_airframe].reshape(3, 3)
        roll, pitch_up, yaw = _quat_to_euler_xyz(self.data.xquat[self.id_airframe])

        terr_z = self.env.surface_height_m(float(pos_w[0]), float(pos_w[1]))
        agl = max(0.0, float(pos_w[2]) - terr_z)
        foot_l_z = float(self.data.xpos[self.id_foot_l][2]) - terr_z
        foot_r_z = float(self.data.xpos[self.id_foot_r][2]) - terr_z
        on_ground = (min(foot_l_z, foot_r_z) < 0.065 and agl < 0.28)

        wind_enu = self.env.wind_velocity_enu(pos_w)
        vel_rel_world = vel_w - wind_enu
        airspeed = float(np.linalg.norm(vel_rel_world))
        vel_air_body = r_body.T @ vel_rel_world
        omega_body = r_body.T @ omega_w

        # Clear generalized applied forces once per physics step before launch push, motors & aero
        self.data.qfrc_applied[:] = 0.0

        # ==============================================================================
        # GROUND WALK -> CLIFF DROP / JUMP -> ADAPTIVE EAGLE FLIGHT -> PERCH
        # ==============================================================================
        if self._phase in ("STAND_IDLE", "WALK"):
            if not on_ground and agl > 0.55:
                # Stepped cleanly off the Alpine cliff ledge -> open wings & fly!
                self._phase = "AIR_FLIGHT"
                self._soar_latch = False
                if thr_cmd < 0.45:
                    self.data.ctrl[0] = 0.50  # Enter Smart Cruise automatically on cliff drop
                    thr_cmd = 0.50
            elif jump_cmd:
                self._phase = "CROUCH_PRELOAD"
                self._launch_t = 0.0
            elif thr_cmd >= 0.03:
                if self._phase != "WALK":
                    self._walk_phi = 0.0
                    self._walk_t = 0.0
                self._phase = "WALK"
            else:
                self._phase = "STAND_IDLE"
        elif self._phase == "CROUCH_LAUNCH":
            self._launch_t += self.dt
            if agl > 0.42 or self._launch_t > 0.15:
                self._phase = "AIR_FLIGHT"
                self._soar_latch = False
                self.data.ctrl[3] = 0.0  # Clear one-shot jump flag after takeoff!
        elif self._phase == "CROUCH_PRELOAD":
            self._launch_t += self.dt
            if self._launch_t >= 0.12:
                self._phase = "CROUCH_LAUNCH"
                self._launch_t = 0.0
        elif self._phase == "AIR_FLIGHT":
            if on_ground and airspeed < 3.6 and (self._perch_req or thr_cmd < 0.08):
                self._phase = "STAND_IDLE"
                self._soar_latch = False

        # Default actuator targets
        mot_gov_thr = 0.0
        roll_diff_cmd = 0.0
        cg_slide_cmd = 0.0
        wrist_fold_cmd = 0.0
        twist_l_cmd = 0.0
        twist_r_cmd = 0.0
        alula_cmd = 0.0
        tail_p_cmd = 0.05
        tail_y_cmd = 0.0
        tail_s_cmd = 0.10
        talon_grip_cmd = 0.0

        # Active pitch stabilizer feedback helper
        pitch_rate_y = float(omega_body[1])  # +q = nose down
        roll_rate_x = float(omega_body[0])   # +p = right wing down

        if self._phase == "STAND_IDLE":
            self._leg_retract = max(0.0, self._leg_retract - 2.5 * self.dt)
            self._pitch_int = 0.0
            hip_l = hip_r = 0.56
            knee_l = knee_r = 0.94
            ank_l = ank_r = -0.38
            if on_ground:
                v_body = r_body.T @ vel_w
                f_stab = r_body @ np.array([-10.0 * float(v_body[0]), -10.0 * float(v_body[1]), 0.0], dtype=float)
                tau_stab = np.array(
                    [-4.5 * roll - 0.55 * roll_rate_x, +4.8 * (pitch_up - 0.03) - 0.55 * pitch_rate_y, 1.8 * (-1.1 * turn_cmd - float(omega_body[2]))],
                    dtype=float,
                )
                com_w = self.data.xipos[self.id_airframe]
                mujoco.mj_applyFT(self.model, self.data, f_stab, r_body @ tau_stab, com_w, self.id_airframe, self.data.qfrc_applied)
            wrist_fold_cmd = 0.44  # Fold wings neatly back when standing on cliff
            tail_p_cmd = -0.06
            tail_y_cmd = 0.30 * turn_cmd
            tail_s_cmd = 0.12

        elif self._phase == "WALK":
            self._leg_retract = max(0.0, self._leg_retract - 2.5 * self.dt)
            self._pitch_int = 0.0
            self._walk_t += self.dt
            # True 180-deg alternating avian step-by-step walk (L leg forward then R leg forward, zero flipping!)
            walk_hz = 1.45 + 1.15 * min(1.0, thr_cmd)
            self._walk_phi = (self._walk_phi + 2.0 * math.pi * walk_hz * self.dt) % (2.0 * math.pi)
            ramp = min(1.0, self._walk_t / 0.18)

            L1, L2 = 0.062, 0.078
            def _step_ik(phi: float) -> tuple[float, float, float]:
                s = math.sin(phi)
                c = math.cos(phi)
                # Swing phase (s > 0): lift foot +20 mm clear and carry from aft (-c) to fwd (+c)
                lift = max(0.0, s) * ramp
                x_h = 0.002 - (0.022 * ramp) * c
                dz = 0.124 - 0.022 * lift
                r_len = max(0.060, min(0.137, math.hypot(x_h, dz)))
                ck = max(-1.0, min(1.0, (r_len * r_len - L1 * L1 - L2 * L2) / (2.0 * L1 * L2)))
                k_ang = math.acos(ck)
                h_ang = math.atan2(x_h, dz) + math.atan2(L2 * math.sin(k_ang), L1 + L2 * ck)
                ank_ang = (h_ang - k_ang) + 0.90 * pitch_up - 0.18 * lift
                return h_ang, k_ang, ank_ang

            hip_l, knee_l, ank_l = _step_ik(self._walk_phi)
            hip_r, knee_r, ank_r = _step_ik(self._walk_phi + math.pi)

            if on_ground:
                v_body = r_body.T @ vel_w
                v_tgt = 0.34 + 0.56 * min(1.0, thr_cmd)
                f_fwd = max(-6.0, min(22.0, 18.0 * (v_tgt - float(v_body[0]))))
                f_lat = -12.0 * float(v_body[1])
                walk_f = r_body @ np.array([f_fwd, f_lat, 0.0], dtype=float)
                walk_tau = np.array(
                    [-4.8 * roll - 0.55 * roll_rate_x, +4.8 * (pitch_up - 0.03) - 0.55 * pitch_rate_y, 1.8 * (-1.2 * turn_cmd - float(omega_body[2]))],
                    dtype=float,
                )
                com_w = self.data.xipos[self.id_airframe]
                mujoco.mj_applyFT(self.model, self.data, walk_f, r_body @ walk_tau, com_w, self.id_airframe, self.data.qfrc_applied)

            mot_gov_thr = 0.0
            wrist_fold_cmd = 0.44
            tail_p_cmd = -0.06
            tail_y_cmd = 0.30 * turn_cmd
            tail_s_cmd = 0.18

        elif self._phase == "CROUCH_PRELOAD":
            self._leg_retract = 0.0
            # Deep Z-crouch storing potential before launch; wings stay parked at top-of-stroke (+27.5 deg)
            hip_l = hip_r = 1.05
            knee_l = knee_r = 1.62
            ank_l = ank_r = -0.57
            mot_gov_thr = 0.0
            wrist_fold_cmd = 0.18
            tail_p_cmd = 0.10
            tail_s_cmd = 0.30
            alula_cmd = 0.38

        elif self._phase == "CROUCH_LAUNCH":
            self._leg_retract = 0.0
            # Explosive RAVEN jump extension: drive feet down under CoM & start full-power wing DOWNSTROKE!
            hip_l = hip_r = 0.16
            knee_l = knee_r = 0.14
            ank_l = ank_r = 0.04
            mot_gov_thr = 1.00
            alula_cmd = 0.42
            tail_s_cmd = 0.32
            wrist_fold_cmd = 0.38 if float(self.data.qvel[self.d_rck_l]) > 0.3 else 0.0
            # Closed-loop pitch/roll/yaw launch stabilizer toward +12 deg nose-up straight climb
            yaw_rate_z = float(omega_body[2])  # +r_rate = yaw LEFT, -r_rate = yaw RIGHT
            p_l_eff = max(-1.0, min(1.0, 3.0 * (math.radians(12.0) - pitch_up) + 0.50 * pitch_rate_y))
            r_l_ctrl = max(-1.0, min(1.0, -2.5 * roll - 0.55 * roll_rate_x))
            tail_p_cmd = max(-0.42, min(0.42, 0.36 * p_l_eff))
            tail_y_cmd = max(-0.34, min(0.34, 0.32 * yaw_rate_z))
            cg_slide_cmd = max(-0.014, min(0.014, -0.012 * p_l_eff))
            sym_l_tw = max(-0.14, min(0.14, 0.08 * p_l_eff + 0.04))
            roll_l_tw = max(-0.10, min(0.10, 0.14 * r_l_ctrl))
            twist_l_cmd = max(-0.22, min(0.22, sym_l_tw + roll_l_tw))
            twist_r_cmd = max(-0.22, min(0.22, sym_l_tw - roll_l_tw))
            # Add upward-forward launch spring assist at exact CoM matching EPFL tendon snap release
            if self._launch_t < 0.130 and min(foot_l_z, foot_r_z) < 0.115:
                push = np.array([56.0, 0.0, 44.0], dtype=float)
                tau_y = -0.60 * p_l_eff
                com_w = self.data.xipos[self.id_airframe]
                mujoco.mj_applyFT(self.model, self.data, push, np.array([0.0, tau_y, 0.0]), com_w, self.id_airframe, self.data.qfrc_applied)

        else:  # AIR_FLIGHT (Smart Adaptive Eagle: Flap / Straight-Soar / Tucked-Swoop / Flare)
            landing_flare = self._perch_req or (agl < 0.45 and thr_cmd < 0.18)
            tgt_retract = 0.0 if landing_flare else 1.0
            self._leg_retract += max(-2.2 * self.dt, min(2.2 * self.dt, tgt_retract - self._leg_retract))

            hip_l = hip_r = (1.0 - self._leg_retract) * 0.56 + self._leg_retract * (-1.10)
            knee_l = knee_r = (1.0 - self._leg_retract) * 0.94 + self._leg_retract * 1.65
            ank_l = ank_r = (1.0 - self._leg_retract) * (-0.38) + self._leg_retract * 0.55
            talon_grip_cmd = 0.85 if (landing_flare and agl < 0.35) else 0.20

            vz = float(vel_w[2])
            u_body = float(vel_air_body[0])
            fdot_cur = 0.5 * (float(self.data.qvel[self.d_rck_l]) + float(self.data.qvel[self.d_rck_r]))

            # Adaptive Real-Eagle Wing Hysteresis (flap when slow/climbing -> soar on 7.45+ m/s or 7.0+ in lift -> swoop fast!)
            in_lift = wind_enu[2] >= 0.45
            soar_enter_v = 8.15 if in_lift else 8.20
            soar_exit_v = 6.30 if in_lift else 6.80
            if self._soar_latch:
                if airspeed < soar_exit_v:
                    self._soar_latch = False
            else:
                if airspeed >= soar_enter_v and pitch_cmd < 0.12 and thr_cmd <= 0.68:
                    self._soar_latch = True

            is_swoop = (not landing_flare) and (pitch_cmd < -0.18 or (airspeed >= 11.2 and thr_cmd < 0.70))
            if landing_flare:
                self._air_submode = "AIR_FLARE"
                mot_gov_thr = 0.15
            elif is_swoop:
                self._air_submode = "AIR_SWOOP"
                mot_gov_thr = 0.0
            elif thr_cmd < 0.20 or (thr_cmd <= 0.68 and self._soar_latch and pitch_cmd < 0.15):
                self._air_submode = "AIR_SOAR"
                mot_gov_thr = 0.0
            else:
                self._air_submode = "AIR_FLAP"
                mot_gov_thr = max(0.84, thr_cmd) if thr_cmd <= 0.68 else thr_cmd

            # Coordinated Bank & Roll/Yaw Stabilizer (tracks chosen heading smoothly when stick is released!)
            yaw_rate_z = float(omega_body[2])  # + = yawing LEFT, - = yawing RIGHT
            if abs(turn_cmd) >= 0.05 or self._yaw_hold is None:
                self._yaw_hold = yaw
            yaw_err = math.atan2(math.sin(yaw - self._yaw_hold), math.cos(yaw - self._yaw_hold))
            roll_tgt = turn_cmd * math.radians(28.0)
            roll_err = roll_tgt - roll
            roll_ctrl = max(-1.0, min(1.0, 3.0 * roll_err - 0.85 * roll_rate_x))
            roll_diff_cmd = 0.0 if abs(turn_cmd) < 0.05 else 0.15 * turn_cmd
            tail_y_cmd = max(
                -0.35,
                min(0.35, 0.34 * turn_cmd + 0.14 * roll_ctrl + 0.36 * yaw_rate_z + (0.28 * yaw_err if abs(turn_cmd) < 0.05 else 0.0)),
            )

            # Pitch Target: gently dive slightly after cliff drop to build 6.8+ m/s airspeed cleanly, then hold climb/cruise!
            speed_scale = min(1.0, max(0.0, (u_body - 4.8) / 2.6))
            dive_assist = -math.radians(8.0) * max(0.0, 1.0 - u_body / 6.5) if (not landing_flare and thr_cmd < 0.75) else 0.0
            climb_bias = math.radians(9.5) * min(1.0, max(0.0, (mot_gov_thr - 0.30) / 0.40))
            glide_bias = math.radians(2.0) if mot_gov_thr < 0.05 else 0.0
            base_pitch = dive_assist + (math.radians(16.0) * pitch_cmd + climb_bias + glide_bias) * speed_scale

            if landing_flare:
                base_pitch = math.radians(16.0)
                tail_s_cmd = 0.40
                alula_cmd = 0.42
                wrist_fold_cmd = 0.0
            elif is_swoop:
                tail_s_cmd = 0.04
                alula_cmd = 0.0
                wrist_fold_cmd = max(0.24, min(0.44, 0.24 + 0.20 * max(0.0, -pitch_cmd)))
            else:
                tail_s_cmd = 0.10 + 0.20 * max(0.0, mot_gov_thr - 0.4)
                alula_cmd = 0.38 if (airspeed < 7.8 or pitch_cmd > 0.15) else 0.08
                if mot_gov_thr < 0.05:
                    # Soaring eagle: hold 1.50 m span wide (just slight tuck on tight high-bank turn)
                    wrist_fold_cmd = 0.18 * abs(turn_cmd)
                elif fdot_cur > 0.45:
                    wrist_fold_cmd = min(0.22, 0.04 * fdot_cur)
                else:
                    wrist_fold_cmd = 0.0

            pitch_err = base_pitch - pitch_up - 0.015 * vz
            self._pitch_int = max(-0.75, min(0.75, self._pitch_int + pitch_err * self.dt))
            p_effort = max(-1.0, min(1.0, 3.6 * pitch_err + 3.5 * self._pitch_int + 0.55 * pitch_rate_y))
            tail_p_cmd = max(-0.42, min(0.42, 0.42 * p_effort))
            cg_slide_cmd = max(-0.014, min(0.014, -0.014 * p_effort))

            sym_twist = max(
                -0.18,
                min(0.18, 0.08 * p_effort + (0.08 if mot_gov_thr > 0.4 else 0.04) + (0.04 if fdot_cur > 0.35 else 0.0)),
            )
            roll_tw = max(-0.14, min(0.14, 0.18 * roll_ctrl))
            twist_l_cmd = max(-0.22, min(0.22, sym_twist + roll_tw))
            twist_r_cmd = max(-0.22, min(0.22, sym_twist - roll_tw))

        # Write servo actuator targets to MuJoCo (indices 5..22)
        self.data.ctrl[5] = cg_slide_cmd
        self.data.ctrl[6] = wrist_fold_cmd
        self.data.ctrl[7] = twist_l_cmd
        self.data.ctrl[8] = twist_r_cmd
        self.data.ctrl[9] = alula_cmd
        self.data.ctrl[10] = tail_p_cmd
        self.data.ctrl[11] = tail_y_cmd
        self.data.ctrl[12] = tail_s_cmd
        # Horizon-stabilized Raptor Head Gimbal (cancels ~75% of body pitch & roll shock)
        self.data.ctrl[13] = max(-0.46, min(0.46, -0.75 * pitch_up))
        self.data.ctrl[14] = max(-0.46, min(0.46, -0.75 * roll))
        self.data.ctrl[15] = hip_l
        self.data.ctrl[16] = knee_l
        self.data.ctrl[17] = ank_l
        self.data.ctrl[18] = hip_r
        self.data.ctrl[19] = knee_r
        self.data.ctrl[20] = ank_r
        self.data.ctrl[21] = talon_grip_cmd
        self.data.ctrl[22] = talon_grip_cmd

        # ==============================================================================
        # CLOSED-LOOP DUAL BLDC MOTOR GOVERNOR + 24-STRIP UNSTEADY AERO SOLVER
        # ==============================================================================
        wm_l = float(self.data.qvel[self.d_mot_l])
        wm_r = float(self.data.qvel[self.d_mot_r])
        wc_l = float(self.data.qvel[self.d_crk_l])
        flap_hz = abs(wc_l) / (2.0 * math.pi)

        crk_l = float(self.data.qpos[self.q_crk_l])
        crk_r = float(self.data.qpos[self.q_crk_r])
        brake_l = brake_r = 0.0
        if mot_gov_thr < 0.02:
            thr_l = thr_r = 0.0
            # Glide/Stand lock: hold wing cranks near graceful soar (+7 deg at crk=1.55) or parked high on ground (0.35)
            crk_tgt = 0.35 if self._phase in ("STAND_IDLE", "WALK", "CROUCH_PRELOAD") else 1.55
            err_l = math.atan2(math.sin(crk_tgt - crk_l), math.cos(crk_tgt - crk_l))
            err_r = math.atan2(math.sin(crk_tgt - crk_r), math.cos(crk_tgt - crk_r))
            brake_l = max(-0.06, min(0.06, 0.028 * err_l - 0.0005 * wm_l))
            brake_r = max(-0.06, min(0.06, 0.028 * err_r - 0.0005 * wm_r))
        else:
            err_sync = math.atan2(math.sin(crk_l - crk_r), math.cos(crk_l - crk_r))
            pll_trim = max(-0.08, min(0.08, 0.14 * err_sync)) if abs(roll_diff_cmd) < 0.02 else 0.0
            hz_cmd = 1.20 + (4.50 - 1.20) * ((mot_gov_thr - 0.02) / 0.98)
            # +roll_diff_cmd means MORE left lift & LESS right lift -> +roll! Keep PLL active unless turning hard
            hz_l = max(0.5, hz_cmd * (1.0 + 0.45 * roll_diff_cmd))
            hz_r = max(0.5, hz_cmd * (1.0 - 0.45 * roll_diff_cmd))
            om_l_tgt = 24.0 * 2.0 * math.pi * hz_l
            om_r_tgt = 24.0 * 2.0 * math.pi * hz_r
            v_est = max(9.5, self.motor_l.last.bus_voltage_v)
            thr_l = max(0.02, min(1.0, (om_l_tgt * self.motor_l.ke) / v_est + 0.0024 * (om_l_tgt - wm_l) - pll_trim))
            thr_r = max(0.02, min(1.0, (om_r_tgt * self.motor_r.ke) / v_est + 0.0024 * (om_r_tgt - wm_r) + pll_trim))

        flap_l = math.radians(27.5) + float(self.data.qpos[self.q_rck_l])
        flap_r = math.radians(27.5) + float(self.data.qpos[self.q_rck_r])
        fdot_l = float(self.data.qvel[self.d_rck_l])
        fdot_r = float(self.data.qvel[self.d_rck_r])
        fddot_l = float(self.data.qacc[self.d_rck_l])
        fddot_r = float(self.data.qacc[self.d_rck_r])

        fold_frac = max(0.0, float(self.data.qpos[self.q_fold_l]) / 0.48)
        tw_l = float(self.data.qpos[self.q_twist_l])
        tw_r = float(self.data.qpos[self.q_twist_r])
        alula_dep = max(0.0, float(self.data.qpos[self.q_alula_l]) / 0.44)
        cg_m = float(self.data.qpos[self.q_bat])
        t_spr = max(0.0, min(1.0, float(self.data.qpos[self.q_tail_s]) / 0.40))
        rho = self.env.air_density_isa(float(pos_w[2]))

        # Note: compute aero forces cleanly with actual air-relative flow (when standing still, wings generate propulsive thrust!)
        ao = self.aero.compute(
            vel_air_body=vel_air_body,
            omega_body=omega_body,
            flap_l=flap_l,
            flap_dot_l=fdot_l,
            flap_ddot_l=fddot_l,
            flap_r=flap_r,
            flap_dot_r=fdot_r,
            flap_ddot_r=fddot_r,
            flap_freq_hz=flap_hz,
            fold_frac=fold_frac,
            twist_bias_rad=0.5 * (tw_l + tw_r),
            feather_splay=0.75 if self._phase != "AIR_FLIGHT" else 0.85,
            alula_deploy=alula_dep,
            tail_pitch_rad=float(self.data.qpos[self.q_tail_p]),
            tail_yaw_rad=float(self.data.qpos[self.q_tail_y]),
            tail_spread=t_spr,
            cg_slide_m=cg_m,
            altitude_agl_m=agl,
            rho=rho,
            roll_twist_rad=0.5 * (tw_l - tw_r),
        )

        i_pack = self.motor_l.last.bus_current_a + self.motor_r.last.bus_current_a
        v_pack = max(8.5, self.motor_l.v_oc - i_pack * self.motor_l.r_int)
        tel_l = self.motor_l.step(thr_l, wm_l, external_load_nm=abs(float(ao.wing_torque_l_nm)) / 24.0, dt=self.dt, v_oc_override=v_pack)
        tel_r = self.motor_r.step(thr_r, wm_r, external_load_nm=abs(float(ao.wing_torque_r_nm)) / 24.0, dt=self.dt, v_oc_override=v_pack)

        gb_drag_l = -((1.0 - self.eta_gb) * abs(tel_l.torque_net_nm) + 2.5e-6 * wm_l) * math.tanh(wm_l / 15.0)
        gb_drag_r = -((1.0 - self.eta_gb) * abs(tel_r.torque_net_nm) + 2.5e-6 * wm_r) * math.tanh(wm_r / 15.0)

        self.data.qfrc_applied[self.d_mot_l] = tel_l.torque_net_nm + gb_drag_l + brake_l
        self.data.qfrc_applied[self.d_mot_r] = tel_r.torque_net_nm + gb_drag_r + brake_r

        # Apply exact 3D aerodynamic forces only above walking threshold or while flapping in launch/air!
        if self._phase in ("CROUCH_LAUNCH", "AIR_FLIGHT") or (airspeed > 3.8 and not on_ground):
            zeros3 = np.zeros(3, dtype=float)
            if ao.force_wing_l_body_n is not None and ao.torque_wing_l_hinge_nm is not None:
                mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_wing_l_body_n, r_body @ ao.torque_wing_l_hinge_nm, self.data.xpos[self.id_rck_l], self.id_rck_l, self.data.qfrc_applied)
            if ao.force_wing_r_body_n is not None and ao.torque_wing_r_hinge_nm is not None:
                mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_wing_r_body_n, r_body @ ao.torque_wing_r_hinge_nm, self.data.xpos[self.id_rck_r], self.id_rck_r, self.data.qfrc_applied)
            com_w = self.data.xipos[self.id_airframe]
            if ao.force_fuse_body_n is not None:
                mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_fuse_body_n, zeros3, com_w, self.id_airframe, self.data.qfrc_applied)
            if ao.force_tail_body_n is not None:
                ft_w = r_body @ ao.force_tail_body_n
                mt_b = np.array([0.0, self.tail_arm * float(ao.force_tail_body_n[2]), -self.tail_arm * float(ao.force_tail_body_n[1])], dtype=float)
                mujoco.mj_applyFT(self.model, self.data, ft_w, r_body @ mt_b, com_w, self.id_airframe, self.data.qfrc_applied)

        mujoco.mj_step(self.model, self.data)
        self.data.qfrc_applied[:] = 0.0

        p_con = self.data.xpos[self.id_con_l] + self.data.xmat[self.id_con_l].reshape(3, 3) @ np.array([0.0, 0.0, 0.065000])
        p_rck = self.data.xpos[self.id_rck_l] + self.data.xmat[self.id_rck_l].reshape(3, 3) @ np.array([0.0, -0.039916, -0.020779])
        pin_err_mm = float(np.linalg.norm(p_con - p_rck)) * 1e3

        mode_label = self._air_submode if self._phase == "AIR_FLIGHT" else self._phase
        return FullBirdTelemetry(
            mode=mode_label,
            motor_l=tel_l,
            motor_r=tel_r,
            aero=ao,
            pos_world=pos_w,
            vel_world=vel_w,
            airspeed_mps=airspeed,
            altitude_agl_m=agl,
            roll_deg=math.degrees(roll),
            pitch_deg=math.degrees(pitch_up),
            yaw_deg=math.degrees(yaw),
            flap_hz=flap_hz,
            battery_slide_mm=cg_m * 1e3,
            leg_retract_frac=self._leg_retract,
            pin_err_mm=pin_err_mm,
        )
