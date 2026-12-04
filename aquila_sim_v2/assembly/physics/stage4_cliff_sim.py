"""
Stage 4 Alpine Cliff-to-Valley Flight, Gravity Physics, Tail Overhaul & Brisk Walking Simulator:
Combines the verified 0.950 kg Stage 3 eagle with real 450 m Alpine Cliff -> Valley terrain:
  - Default 0.0 m/s calm air (no stationary headwind treadmill!): real -9.80665 m/s^2 gravity pulls cliff
    launches into natural downward acceleration before wings catch air for forward cruise, climb, soar & swoop.
  - Optional [T] Ridge Wind (0 <-> 3.5 m/s up the cliff slope) + 3 valley convective thermal columns.
  - Overhauled 4-DOF Tail: calm low-pass-filtered sleek ground posture (zero every-0.1s twitching!) and
    high-authority aerodynamic pitch/bank/yaw/fan deflection in flight, swoop & flare.
  - Brisk zero-cheat bipedal walking (~0.40 m/s at 2.6-2.9 Hz) right up to and off the cliff overlook.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from aquila_sim_v2.core.aerodynamics import AeroOutput
from aquila_sim_v2.core.environment import EnvironmentModel
from aquila_sim_v2.core.sensor_suite import EagleSensorSuite
from ..cad.build_stage1_wing_bench import SH_SWEEP_MAX_RAD
from ..cad.build_stage2_leg_bench import (
    STAND_ANKLE_PITCH,
    STAND_FOOT_PITCH,
    STAND_HIP_PITCH,
    STAND_KNEE_PITCH,
)
from .stage3_integrated_sim import Stage3IntegratedSim, _quat_to_euler_xyz


@dataclass
class Stage4Telemetry:
    mode: str
    lift_n: float
    thrust_n: float
    drag_n: float
    pos_world: np.ndarray
    vel_world: np.ndarray
    airspeed_mps: float
    ground_speed_mps: float
    altitude_asl_m: float
    altitude_agl_m: float
    foot_clearance_m: float
    thermal_updraft_mps: float
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    tail_roll_deg: float
    tail_pitch_deg: float
    tail_yaw_deg: float
    tail_spread_pct: float
    flap_hz: float
    fold_pct: float
    wingspan_m: float
    battery_slide_mm: float
    pin_err_mm: float
    aero: AeroOutput
    motor_l_w: float
    motor_r_w: float
    bus_voltage_v: float
    net_thrust_n: float = 0.0
    ground_wing_mode: bool = False
    ground_flap_only: bool = False
    takeoff_active: bool = False
    takeoff_stage: str = "OFF"
    swoop_active: bool = False
    flare_active: bool = False
    imu_roll_deg: float = 0.0
    imu_pitch_deg: float = 0.0
    touch_l_n: float = 0.0
    touch_r_n: float = 0.0
    world_mode: str = "cliff"
    autoland_active: bool = False
    autoland_stage: str = "OFF"
    autoland_target_x: float = 0.0
    autoland_target_y: float = 0.0
    autoland_target_z: float = 0.0
    autoland_dist_m: float = 0.0
    lidar_agl_m: float = 0.0
    cliff_drop_m: float = 0.0
    pitot_airspeed_mps: float = 0.0
    yaw_mag_deg: float = 0.0
    gnss_pos_m: tuple[float, float, float] = (0.0, 0.0, 0.0)


class Stage4CliffSim(Stage3IntegratedSim):
    """Real outdoor gravity flight, cliff/flat worlds, auto-land, calmed ground tail & brisk walking."""

    def __init__(self, mjcf_path: Path | None = None, world: str = "cliff") -> None:
        here = Path(__file__).resolve().parents[1]
        w_norm = str(world).strip().lower()
        self._world_mode = w_norm if w_norm in ("flat", "gimbal") else "cliff"
        self.env = self._make_env(self._world_mode)
        self._tail_filt = np.array([0.0, 0.12, 0.0, 0.09], dtype=float)
        self._air_flap_latch = True
        self._ground_wing_mode = False
        self._ground_flap_only = False
        self._ground_takeoff_active = False
        self._ground_takeoff_stage = "OFF"
        self._swoop_req = False
        self._ground_flap_t = 0.0
        self._jump_power_takeoff = False
        self._leg_retract = 0.0
        self._runout_v0 = 0.0
        self._runout_yield = 0.0
        self._al_active = False
        self._al_mode = "OFF"
        self._al_stage = "OFF"
        self._al_fold_spoil = 0.0
        self._al_target_xy = (0.0, 0.0)
        self._al_target_z = 0.0
        self._al_orbit_dir = 1.0
        self._al_speed_boost = False
        self._al_pre_flare_pos: tuple[float, float] | None = None
        self._imu_q = np.array([1.0, 0.0, 0.0, 0.0], dtype=float)
        self._imu_roll = 0.0
        self._imu_pitch_up = 0.0
        self._imu_gyro_f = np.zeros(3, dtype=float)
        self._imu_gyro_wb = np.zeros(3, dtype=float)
        self._imu_acc_lp = np.array([0.0, 0.0, 9.80665], dtype=float)
        self._imu_touch_l = 0.0
        self._imu_touch_r = 0.0
        self._imu_toe_bias_l = 0.0
        self._imu_toe_bias_r = 0.0
        self._imu_impact_g = 1.0
        self._last_aero: AeroOutput | None = None
        self._aero_substep_idx = 0
        self._foot_geom_ids: list[int] = []
        self._skim_active = False
        if self._world_mode == "gimbal":
            default_xml = here / "mjcf" / "stage4_gimbal_bird.xml"
            if mjcf_path is None and not default_xml.exists():
                from aquila_sim_v2.assembly.cad.build_stage4_cliff_world import write_stage4_gimbal_mjcf
                write_stage4_gimbal_mjcf(default_xml)
        elif self._world_mode == "flat":
            default_xml = here / "mjcf" / "stage4_flat_bird.xml"
        else:
            default_xml = here / "mjcf" / "stage4_cliff_bird.xml"
        super().__init__(mjcf_path=mjcf_path or default_xml)
        self.id_tail_gimbal = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "tail_gimbal")

        def _sadr(name: str) -> int:
            sid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SENSOR, name)
            return int(self.model.sensor_adr[sid]) if sid >= 0 else -1

        self.adr_imu_gyro = _sadr("imu_gyro")
        self.adr_imu_accel = _sadr("imu_accel")
        self.adr_touch_l = (_sadr("touch_foot_l"), _sadr("touch_toe_fwd_l"), _sadr("touch_toe_aft_l"))
        self.adr_touch_r = (_sadr("touch_foot_r"), _sadr("touch_toe_fwd_r"), _sadr("touch_toe_aft_r"))

        def _jadr(name: str) -> tuple[int, int]:
            jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name)
            return int(self.model.jnt_qposadr[jid]), int(self.model.jnt_dofadr[jid])

        self._leg_qd_l = tuple(_jadr(n) for n in ("hip_pitch_l_joint", "knee_pitch_l_joint", "ankle_pitch_l_joint", "foot_pitch_l_joint"))
        self._leg_qd_r = tuple(_jadr(n) for n in ("hip_pitch_r_joint", "knee_pitch_r_joint", "ankle_pitch_r_joint", "foot_pitch_r_joint"))
        self._foot_geom_ids = [
            gid for gid in range(self.model.ngeom)
            if (mujoco.mj_id2name(self.model, mujoco.mjtObj.mjOBJ_GEOM, gid) or "").startswith(("foot_", "toe_"))
        ]
        self._foot_fric_orig = self.model.geom_friction[self._foot_geom_ids].copy() if self._foot_geom_ids else np.zeros((0, 3))
        self._foot_prio_orig = self.model.geom_priority[self._foot_geom_ids].copy() if self._foot_geom_ids else np.zeros(0, dtype=int)
        self._skim_active = False
        self.sensors = EagleSensorSuite(self.model)
        if self._world_mode == "gimbal":
            self._phase = "AIR_FLIGHT"
            self._air_flap_latch = False
            self.data.ctrl[3] = 5.5
        self._sync_imu_from_pose()

    def _imu_rot_mat(self) -> np.ndarray:
        mat = np.zeros(9, dtype=float)
        mujoco.mju_quat2Mat(mat, self._imu_q)
        return mat.reshape(3, 3)

    def _sync_imu_from_pose(self) -> None:
        self._imu_q = np.array(self.data.xquat[self.id_airframe], dtype=float)
        q_n = float(np.linalg.norm(self._imu_q))
        if q_n > 1e-8:
            self._imu_q /= q_n
        r0, p0, _ = _quat_to_euler_xyz(self._imu_q)
        self._imu_roll = r0
        self._imu_pitch_up = p0
        self._imu_gyro_f[:] = 0.0
        self._imu_gyro_wb[:] = 0.0
        self._imu_acc_lp = np.array([9.80665 * math.sin(p0), 9.80665 * math.sin(r0) * math.cos(p0), 9.80665 * math.cos(r0) * math.cos(p0)], dtype=float)
        self._imu_touch_l = 0.0
        self._imu_touch_r = 0.0
        self._imu_toe_bias_l = 0.0
        self._imu_toe_bias_r = 0.0
        self._imu_impact_g = 1.0
        if hasattr(self, "sensors"):
            mujoco.mj_forward(self.model, self.data)
            self.sensors.reset(self.data)

    def _update_imu(self, dt_step: float, flap_hz_est: float, speed_est: float) -> tuple[float, float, float, float, float]:
        """Fuse onboard 3D IMU quaternion gyro + ground gravity accel + foot touch sensors with wingbeat filter."""
        if self.adr_imu_gyro >= 0 and self.adr_imu_accel >= 0:
            g_raw = np.asarray(self.data.sensordata[self.adr_imu_gyro:self.adr_imu_gyro + 3], dtype=float)
            a_raw = np.asarray(self.data.sensordata[self.adr_imu_accel:self.adr_imu_accel + 3], dtype=float)
        else:
            g_raw = np.asarray(self.data.qvel[self.d_root + 3:self.d_root + 6], dtype=float)
            r0, p0, _ = _quat_to_euler_xyz(self.data.xquat[self.id_airframe])
            a_raw = np.array([9.80665 * math.sin(p0), 9.80665 * math.sin(r0) * math.cos(p0), 9.80665 * math.cos(r0) * math.cos(p0)])

        if self._phase in ("AIR_FLIGHT", "CATAPULT_LAUNCH"):
            a_fast = dt_step / (dt_step + 0.0004)
            self._imu_gyro_f += a_fast * (g_raw - self._imu_gyro_f)
            tau_wb = 0.006 if flap_hz_est > 1.5 else 0.001
        else:
            self._imu_gyro_f[:] = g_raw
            tau_wb = 0.002
        a_wb = dt_step / (dt_step + tau_wb)
        self._imu_gyro_wb += a_wb * (g_raw - self._imu_gyro_wb)

        a_lp = dt_step / (dt_step + 0.10)
        self._imu_acc_lp += a_lp * (a_raw - self._imu_acc_lp)
        self._imu_impact_g = float(np.linalg.norm(a_raw)) / 9.80665

        # Exact 3D SO(3) gyro quaternion integration (zero gimbal lock across steep dives & 45+ deg bank turns)
        wx, wy, wz = float(g_raw[0]), float(g_raw[1]), float(g_raw[2])
        wn = math.sqrt(wx * wx + wy * wy + wz * wz)
        ang = wn * dt_step
        if ang > 1e-9:
            half = 0.5 * ang
            s_a = math.sin(half) / wn
            dq = np.array([math.cos(half), wx * s_a, wy * s_a, wz * s_a], dtype=float)
            qw, qx, qy, qz = self._imu_q
            dw, dx, dy, dz = dq
            self._imu_q = np.array([
                qw * dw - qx * dx - qy * dy - qz * dz,
                qw * dx + qx * dw + qy * dz - qz * dy,
                qw * dy - qx * dz + qy * dw + qz * dx,
                qw * dz + qx * dy - qy * dx + qz * dw,
            ], dtype=float)
            self._imu_q /= max(1e-9, float(np.linalg.norm(self._imu_q)))

        if self.adr_touch_l[0] >= 0 and self.adr_touch_r[0] >= 0:
            hl, fl, al = (float(self.data.sensordata[i]) for i in self.adr_touch_l)
            hr, fr, ar = (float(self.data.sensordata[i]) for i in self.adr_touch_r)
            tl_raw, tr_raw = hl + fl + al, hr + fr + ar
            bl_raw, br_raw = fl - al, fr - ar
        else:
            tl_raw = tr_raw = bl_raw = br_raw = 0.0
        a_t = dt_step / (dt_step + 0.003)
        self._imu_touch_l += a_t * (tl_raw - self._imu_touch_l)
        self._imu_touch_r += a_t * (tr_raw - self._imu_touch_r)
        self._imu_toe_bias_l += a_t * (bl_raw - self._imu_toe_bias_l)
        self._imu_toe_bias_r += a_t * (br_raw - self._imu_toe_bias_r)

        # Extract IMU roll/pitch, blending gently toward accel gravity ONLY when resting nearly motionless on ground
        self._imu_roll, self._imu_pitch_up, yaw_imu = _quat_to_euler_xyz(self._imu_q)
        acc_norm = float(np.linalg.norm(self._imu_acc_lp))
        touch_sum = self._imu_touch_l + self._imu_touch_r
        if touch_sum > 4.5 and speed_est < 0.15 and wn < 0.25 and 8.8 <= acc_norm <= 10.8 and abs(float(self._imu_acc_lp[2])) > 0.5:
            ax_l, ay_l, az_l = (float(x) for x in self._imu_acc_lp)
            acc_roll = math.atan2(ay_l, az_l)
            acc_pitch = math.atan2(ax_l, math.hypot(ay_l, az_l))
            if abs(acc_pitch) < 1.00 and abs(acc_roll) < 1.00:
                k_comp = min(0.02, 0.8 * dt_step)
                r_err = math.atan2(math.sin(acc_roll - self._imu_roll), math.cos(acc_roll - self._imu_roll))
                self._imu_roll += k_comp * r_err
                self._imu_pitch_up += k_comp * (acc_pitch - self._imu_pitch_up)
                cr, sr = math.cos(0.5 * self._imu_roll), math.sin(0.5 * self._imu_roll)
                cp, sp = math.cos(-0.5 * self._imu_pitch_up), math.sin(-0.5 * self._imu_pitch_up)
                cy, sy = math.cos(0.5 * yaw_imu), math.sin(0.5 * yaw_imu)
                self._imu_q = np.array([
                    cr * cp * cy + sr * sp * sy,
                    sr * cp * cy - cr * sp * sy,
                    cr * sp * cy + sr * cp * sy,
                    cr * cp * sy - sr * sp * cy,
                ], dtype=float)
                self._imu_q /= max(1e-9, float(np.linalg.norm(self._imu_q)))

        return (
            self._imu_roll,
            self._imu_pitch_up,
            float(self._imu_gyro_f[0]),
            float(self._imu_gyro_f[1]),
            float(self._imu_gyro_f[2]),
        )

    @staticmethod
    def _make_env(world_mode: str) -> EnvironmentModel:
        if world_mode in ("flat", "gimbal"):
            env = EnvironmentModel(flat_world=True)
            env.set_weather(wind_speed_m_s=0.0, wind_dir_deg=180.0, turbulence=0.0, thermals_enabled=False)
        else:
            env = EnvironmentModel(cliff_world=True, cliff_sheer=True)
            env.set_weather(wind_speed_m_s=0.0, wind_dir_deg=180.0, turbulence=0.0, thermals_enabled=True)
        return env

    def reset(self) -> None:
        self.env = self._make_env(self._world_mode)
        self._tail_filt = np.array([0.0, 0.12, 0.0, 0.09], dtype=float)
        self._air_flap_latch = True
        self._ground_wing_mode = False
        self._ground_flap_only = False
        self._ground_takeoff_active = False
        self._ground_takeoff_stage = "OFF"
        self._swoop_req = False
        self._ground_flap_t = 0.0
        self._jump_power_takeoff = False
        self._leg_retract = 0.0
        self._runout_v0 = 0.0
        self._runout_yield = 0.0
        self._al_active = False
        self._al_mode = "OFF"
        self._al_stage = "OFF"
        self._al_fold_spoil = 0.0
        self._al_target_xy = (0.0, 0.0)
        self._al_target_z = 0.0
        self._al_orbit_dir = 1.0
        self._al_speed_boost = False
        self._al_cushion_on = False
        self._al_pre_flare_pos = None
        self._last_aero = None
        self._aero_substep_idx = 0
        self._set_takeoff_skim(False)
        super().reset()
        if self._world_mode == "gimbal":
            self._phase = "AIR_FLIGHT"
            self._air_flap_latch = False
            self.data.ctrl[3] = 5.5
        if hasattr(self, "id_airframe"):
            self._sync_imu_from_pose()

    def set_air_flap_latch(self, enabled: bool) -> None:
        self._air_flap_latch = bool(enabled)

    def set_ground_wing_mode(self, enabled: bool) -> None:
        val = bool(enabled)
        if val:
            self._ground_flap_only = False
        if self._ground_wing_mode == val:
            return
        self._ground_wing_mode = val
        self._ground_flap_t = 0.0

    def set_ground_flap_only(self, enabled: bool) -> None:
        """Enable/disable stationary wing-flapping on land without walking."""
        val = bool(enabled)
        if val:
            self._ground_wing_mode = False
            self._ground_takeoff_active = False
            self._ground_takeoff_stage = "OFF"
            self._perch_req = False
        self._ground_flap_only = val
        self._ground_flap_t = 0.0

    def start_wing_takeoff(self) -> None:
        """Arm real-aerodynamics Wing-Thrust Takeoff (no spring catapult launch)."""
        self.cancel_autoland()
        self._ground_flap_only = False
        self._swoop_req = False
        self._perch_req = False
        self._ground_wing_mode = True
        self._air_flap_latch = True
        self._ground_takeoff_active = True
        self._ground_takeoff_stage = "CLIMB" if self._phase == "AIR_FLIGHT" else "ROLL"
        self._ground_flap_t = 0.0
        self.data.ctrl[0] = 1.0
        self.data.ctrl[2] = +0.24

    def _set_takeoff_skim(self, enabled: bool) -> None:
        if not self._foot_geom_ids or bool(enabled) == self._skim_active:
            return
        self._skim_active = bool(enabled)
        if self._skim_active:
            self.model.geom_friction[self._foot_geom_ids, 0] = 0.015
            self.model.geom_priority[self._foot_geom_ids] = 1
        else:
            self.model.geom_friction[self._foot_geom_ids] = self._foot_fric_orig
            self.model.geom_priority[self._foot_geom_ids] = self._foot_prio_orig

    def cancel_wing_takeoff(self) -> None:
        """Cancel assisted Wing-Thrust Takeoff and hand full manual control to the pilot."""
        self._ground_takeoff_active = False
        self._ground_takeoff_stage = "OFF"
        self._set_takeoff_skim(False)

    def _step_wing_takeoff(self) -> None:
        """Drive genuine wing-flapping thrust & climb controls using onboard sensors until airborne climbing."""
        if not self._ground_takeoff_active:
            return
        sf = self.sensors.frame
        agl = sf.lidar_agl_m
        roll_t = self._imu_roll
        pitch_t = -self._imu_pitch_up
        if (abs(roll_t) > 0.92 or abs(pitch_t) > 0.92) and agl < 0.24:
            self.cancel_wing_takeoff()
            return
        vz = float(sf.gnss_vel_enu[2])
        self._swoop_req = False
        self._perch_req = False
        self._air_flap_latch = True
        if self._phase in ("AIR_FLIGHT",):
            self._ground_takeoff_stage = "CLIMB"
            self.data.ctrl[0] = 1.0
            pos_spd = sf.pitot_airspeed_mps
            pitch_up = -pitch_t
            if agl < 1.2:
                # Clear runway smoothly on lifting climb attitude (never nose-down into ground 0.38m away!)
                self.data.ctrl[2] = +0.02 if pitch_up > 0.22 else +0.14
            elif pos_spd < 4.6:
                self.data.ctrl[2] = +0.02 if pitch_up > 0.18 else +0.12
            else:
                self.data.ctrl[2] = +0.04 if (pitch_up > 0.30 or vz > 2.4) else +0.26
            if agl >= 10.0 or (self._mode_t > 9.0 and agl >= 5.5):
                self._ground_takeoff_active = False
                self._ground_takeoff_stage = "OFF"
                self._set_takeoff_skim(False)
                self.data.ctrl[0] = 0.80
                self.data.ctrl[2] = +0.04
        else:
            self._ground_takeoff_stage = "ROLL"
            self._ground_wing_mode = True
            self.data.ctrl[0] = 1.0
            self.data.ctrl[2] = +0.18

    def set_swoop_request(self, active: bool) -> None:
        self._swoop_req = bool(active)
        if active:
            self._perch_req = False

    def terrain_slope_at(self, x_m: float, y_m: float, radius_m: float = 6.0) -> tuple[float, float]:
        """Return (center_z, max_slope) around (x_m, y_m) strictly from onboard scanned LiDAR points."""
        return self.sensors.estimate_ground_and_slope(x_m, y_m, radius_m=max(radius_m, 8.0))

    def _find_best_landing_spot(self) -> tuple[float, float, float]:
        """Score open flat unobstructed terrain near/ahead strictly from real LiDAR beam hits."""
        sf = self.sensors.frame
        px, py, pz = float(sf.gnss_pos_enu[0]), float(sf.gnss_pos_enu[1]), float(sf.baro_alt_m)
        vx, vy = float(sf.gnss_vel_enu[0]), float(sf.gnss_vel_enu[1])
        v_h = math.hypot(vx, vy)
        trk = math.atan2(vy, vx) if v_h > 2.2 else sf.yaw_mag_rad
        return self.sensors.find_flat_landing_spot_from_scans(
            px=px,
            py=py,
            pz=pz,
            track_yaw=trk,
            wind_xy=self.env.base_wind_enu[:2],
        )

    def start_autoland(self, target_xy: tuple[float, float] | None = None) -> tuple[float, float, float]:
        """Arm real-sensor Auto-Land (`target_xy=None` -> best flat LiDAR scan ahead; else land at `(x, y)`)."""
        mujoco.mj_forward(self.model, self.data)
        self._imu_q = np.array(self.data.xquat[self.id_airframe], dtype=float)
        qn = float(np.linalg.norm(self._imu_q))
        if qn > 1e-8:
            self._imu_q /= qn
        r_est = self._imu_rot_mat()
        pos_w = self.data.xpos[self.id_airframe]
        sf = self.sensors.update(self.data, r_body_est=r_est, wind_enu=self.env.wind_velocity_enu(pos_w), force_refresh=True)

        if target_xy is None:
            tx, ty, tz = self._find_best_landing_spot()
            self._al_mode = "AUTO_BEST"
        else:
            tx, ty = float(target_xy[0]), float(target_xy[1])
            tz, _ = self.terrain_slope_at(tx, ty)
            self._al_mode = "TARGET_XY"
        self._al_target_xy = (tx, ty)
        self._al_target_z = tz
        brg = math.atan2(ty - float(sf.gnss_pos_enu[1]), tx - float(sf.gnss_pos_enu[0]))
        herr = math.atan2(math.sin(brg - sf.yaw_mag_rad), math.cos(brg - sf.yaw_mag_rad))
        self._al_orbit_dir = 1.0 if herr >= 0.0 else -1.0
        self._al_speed_boost = False
        self._al_cushion_on = False
        self._al_fold_spoil = 0.0
        self._al_stage = "LANDED" if self._phase == "STAND" else "APPROACH"
        self._al_active = self._phase != "STAND"
        if not self._al_active:
            self._al_stage = "LANDED"
        self._swoop_req = False
        return tx, ty, tz

    def cancel_autoland(self) -> None:
        """Disarm Auto-Land immediately and return full stick/throttle control to the pilot."""
        if self._al_active or self._al_stage not in ("OFF", "LANDED"):
            if self._al_stage in ("ORBIT", "APPROACH", "FINAL", "FLARE"):
                self._perch_req = False
                self._swoop_req = False
        self._al_active = False
        self._al_mode = "OFF"
        self._al_stage = "OFF"
        self._al_fold_spoil = 0.0

    def _step_autoland(self) -> None:
        """Compute genuine aerodynamic/leg commands strictly from onboard sensors (`LiDAR` + `Pitot` + `GNSS` + `IMU`)."""
        if not self._al_active:
            return
        sf = self.sensors.frame
        roll_t, pitch_t = self._imu_roll, -self._imu_pitch_up
        yaw = sf.yaw_mag_rad
        px, py, pz = float(sf.gnss_pos_enu[0]), float(sf.gnss_pos_enu[1]), float(sf.baro_alt_m)
        vx, vy, vz = float(sf.gnss_vel_enu[0]), float(sf.gnss_vel_enu[1]), float(sf.gnss_vel_enu[2])
        agl = sf.lidar_agl_m
        tx, ty = self._al_target_xy
        if self._al_mode == "TARGET_XY":
            tz_scan, _ = self.terrain_slope_at(tx, ty)
            self._al_target_z = tz_scan
        tz = self._al_target_z
        dx, dy = tx - px, ty - py
        dist = math.hypot(dx, dy)
        h_above = pz - tz

        # Safety check: if crashed or fully settled upright on STAND, finish cleanly
        if (abs(roll_t) > 0.92 or abs(pitch_t) > 0.92) and agl < 0.24:
            self.data.ctrl[0] = 0.0
            self.data.ctrl[1] = 0.0
            self.data.ctrl[2] = 0.0
            self._perch_req = False
            self._al_active = False
            self._al_stage = "OFF"
            return

        if self._phase == "STAND":
            self.data.ctrl[0] = 0.0
            self.data.ctrl[1] = 0.0
            self.data.ctrl[2] = 0.0
            self._perch_req = False
            self._al_active = False
            self._al_stage = "LANDED"
            return

        if self._phase == "LAND_RUNOUT":
            self._al_stage = "RUNOUT"
            self.data.ctrl[0] = 0.0
            self.data.ctrl[1] = 0.0
            self.data.ctrl[2] = 0.0
            return

        if self._phase in ("WALK", "GROUND_WING"):
            self._ground_wing_mode = False
            self.data.ctrl[0] = 0.0
            self.data.ctrl[1] = 0.0
            self.data.ctrl[2] = 0.0
            self._al_stage = "RUNOUT"
            return

        if self._phase in ("CROUCH_PRELOAD", "CATAPULT_LAUNCH"):
            self._al_stage = "APPROACH"
            self.data.ctrl[0] = 0.72
            self.data.ctrl[1] = 0.0
            self.data.ctrl[2] = +0.08
            return

        # Airborne guidance in AIR_FLIGHT using Pitot + GNSS + Magnetometer + LiDAR AGL
        airspeed = sf.pitot_airspeed_mps
        v_h = math.hypot(vx, vy)
        track_yaw = math.atan2(vy, vx) if v_h > 2.2 else yaw
        brg_tgt = math.atan2(dy, dx)
        hdg_err_tgt = math.atan2(math.sin(brg_tgt - track_yaw), math.cos(brg_tgt - track_yaw))

        self._swoop_req = False
        self._al_fold_spoil = 0.0
        flare_lead = max(7.0, min(12.5, 1.45 * airspeed - 1.5))

        # 1. Flare Trigger: flare near ~1.25 m AGL ahead of touchdown target
        cliff_tgt = (self._world_mode == "cliff" and self._al_mode == "TARGET_XY")
        agl_gate = 1.44 if cliff_tgt else 1.32
        should_flare = (
            (self._al_stage == "FLARE" and agl < 5.0)
            or (dist <= flare_lead and agl <= agl_gate and h_above <= (agl_gate + 0.18) and abs(hdg_err_tgt) < 0.90 and airspeed > 2.4)
            or (agl <= 1.18 and vz < 0.05 and airspeed > 2.8 and (dist <= 24.0 or self._al_mode == "AUTO_BEST"))
        )
        if should_flare:
            self._al_stage = "FLARE"
            self._perch_req = True
            self.set_air_flap_latch(False)
            self.data.ctrl[0] = 0.0
            self.data.ctrl[1] = max(-0.18, min(0.18, -0.28 * hdg_err_tgt)) if (dist > 6.5 and abs(hdg_err_tgt) < 0.75 and agl > 1.05 and airspeed > 5.2) else 0.0
            self.data.ctrl[2] = 0.0
            return

        self._perch_req = False
        slope_nom = 0.115
        # Aim glide slope slightly short of target (further lead on cliff TARGET_XY to bleed steep excess altitude before flare)
        lead_m = 13.5 if cliff_tgt else 10.5
        h_des = max(0.36, slope_nom * max(0.0, dist - lead_m) + 0.38)
        h_err = h_above - h_des

        # Hysteresis speed-protection boost so gentle turns/glides never stall (don't accelerate into 9+ m/s right before flare!)
        if airspeed < (5.7 if (dist < 36.0 and agl > 1.8) else 6.3):
            self._al_speed_boost = True
        elif airspeed > (6.8 if dist < 36.0 else 7.6):
            self._al_speed_boost = False

        # 2. Orbit / Holding Pattern if too high/steep for target glide (never low-altitude spiral over AUTO_BEST!)
        if self._al_mode == "AUTO_BEST" and agl < 5.0 and ((dist < 10.0) or abs(hdg_err_tgt) > 1.25):
            # In AUTO_BEST at low AGL, seamlessly advance landing spot along clear valley ahead instead of whipping a U-turn
            ahead_d = max(20.0, min(42.0, 5.5 * max(1.0, agl) + 10.0))
            nx, ny = px + ahead_d * math.cos(track_yaw), py + ahead_d * math.sin(track_yaw)
            nz, nsl = self.terrain_slope_at(nx, ny, radius_m=6.0)
            if nsl <= 0.16 and abs(nx) < 380.0 and abs(ny) < 380.0:
                self._al_target_xy = (nx, ny)
                self._al_target_z = nz
                tx, ty, tz = nx, ny, nz
                dx, dy = tx - px, ty - py
                dist = math.hypot(dx, dy)
                h_above = pz - tz
                brg_tgt = math.atan2(dy, dx)
                hdg_err_tgt = math.atan2(math.sin(brg_tgt - track_yaw), math.cos(brg_tgt - track_yaw))

        allow_orbit = (self._al_mode != "AUTO_BEST") or (agl > 6.0)
        slope_orb_hi = 0.25 if self._al_mode == "TARGET_XY" else 0.32
        slope_orb_lo = 0.105 if self._al_mode == "TARGET_XY" else 0.160
        dist_orb_min = 38.0 if self._al_mode == "TARGET_XY" else 24.0
        need_orbit = allow_orbit and (
            (h_above > max(6.5, slope_orb_hi * dist + 2.5) and agl > 5.2)
            or (dist < 22.0 and abs(hdg_err_tgt) > 1.20 and h_above > 4.6 and agl > 4.6)
        )
        if self._al_stage == "ORBIT":
            need_orbit = allow_orbit and not (
                (agl <= 4.4)
                or (
                    h_above <= max(3.8, slope_orb_lo * dist + 0.7)
                    and dist >= dist_orb_min
                )
            )

        if need_orbit:
            self._al_stage = "ORBIT"
            r_hold = max(46.0, min(64.0, 2.5 * max(h_above, 8.0)))
            phi_rel = math.atan2(py - ty, px - tx)
            phi_aim = phi_rel + self._al_orbit_dir * 0.48
            ax = tx + r_hold * math.cos(phi_aim)
            ay = ty + r_hold * math.sin(phi_aim)
            if self._world_mode == "cliff" and tz < 5.0 and px < 14.0 and h_above > 10.0:
                ax = max(ax, 42.0)
            brg_orb = math.atan2(ay - py, ax - px)
            err_orb = math.atan2(math.sin(brg_orb - track_yaw), math.cos(brg_orb - track_yaw))
            self.data.ctrl[1] = max(-0.26, min(0.26, -0.75 * err_orb))
            if self._al_speed_boost or agl < 1.35:
                self.set_air_flap_latch(True)
                self.data.ctrl[0] = 0.72
                self.data.ctrl[2] = +0.06
            elif h_above > (22.0 if cliff_tgt else 12.0) and airspeed >= 7.2:
                self.set_air_flap_latch(False)
                self._swoop_req = True
                self.data.ctrl[0] = 0.0
                self.data.ctrl[2] = -0.22 if self._al_mode == "TARGET_XY" else -0.32
            else:
                self.set_air_flap_latch(False)
                self._al_fold_spoil = max(0.0, min(0.36, 0.10 + 0.04 * h_above))
                self.data.ctrl[0] = 0.0
                self.data.ctrl[2] = -0.18 if (cliff_tgt and h_above > 8.0) else (-0.15 if airspeed < 10.2 else -0.06)
            return

        # 3. Approach / Final Glide Alignment toward (tx, ty)
        in_final = dist < 42.0 and abs(hdg_err_tgt) < 0.48 and h_err < 2.2
        self._al_stage = "FINAL" if in_final else "APPROACH"

        # Power + glide-slope pitch control (keep pitch >= -0.19 in final to stay in AIR_SOAR)
        need_flap = (
            (h_err < -0.90 and not (h_above > 1.5 and airspeed > 7.8))
            or (agl < 1.45 and dist > 18.0)
            or (agl < 2.4 and abs(hdg_err_tgt) > 0.85 and dist > 10.0)
            or (self._al_speed_boost and (h_above < 3.4 or airspeed < 5.8))
        )

        turn_cap = 0.40 if (in_final or h_above < 4.5 or not self._al_speed_boost) else 0.48
        if need_flap or self._air_submode == "AIR_FLAP":
            # Level wings while power-flapping in low/mid-altitude autoland to avoid asymmetric stroke roll divergence
            turn_cap = 0.14 if agl < 4.5 else 0.22
        elif dist < 12.0 and agl < 2.4:
            # Never snap into a low-altitude bank circle right over the target
            turn_cap = 0.16
        elif agl < 3.4 and abs(hdg_err_tgt) > 0.70:
            turn_cap = 0.24
        turn_gain = 1.15 if in_final else 1.05
        self.data.ctrl[1] = max(-turn_cap, min(turn_cap, -turn_gain * hdg_err_tgt))

        if need_flap:
            self.set_air_flap_latch(True)
            self._al_fold_spoil = 0.0
            thr = 0.56 + 0.14 * max(0.0, -h_err) + 0.14 * max(0.0, 6.2 - airspeed)
            if abs(hdg_err_tgt) > 0.45 and agl < 14.0:
                thr = max(thr, 0.72)
            self.data.ctrl[0] = max(0.46, min(0.95, thr))
            self.data.ctrl[2] = max(-0.04, min(+0.34, +0.04 + 0.10 * max(0.0, -h_err) + (0.08 if agl < 2.0 else 0.0)))
        else:
            self.set_air_flap_latch(False)
            self.data.ctrl[0] = 0.0
            # Wing-tuck descent spoiler: only when roughly aligned (never stall during turns)
            if agl > 0.95 and abs(hdg_err_tgt) < 0.38 and (h_err > 0.15 or (in_final and dist < 38.0 and airspeed > 6.6)):
                spoil_cap = 0.44 if (cliff_tgt and h_err > 1.15 and agl > 2.15 and dist > 14.0) else 0.36
                spoil_spd = max(0.0, 0.08 * (airspeed - 6.4)) if (in_final and dist < 38.0) else 0.0
                self._al_fold_spoil = max(0.0, min(spoil_cap, 0.10 + 0.12 * max(0.0, h_err) + spoil_spd))
            else:
                self._al_fold_spoil = 0.0
            if h_err > 0.85 and h_above > 4.6 and dist > 12.0 and abs(hdg_err_tgt) < 0.45 and airspeed >= 6.8:
                # Steep direct swoop descent above 4.6 m (AIR_SWOOP clamps pitch-up below 4.5 m)
                self._swoop_req = True
                self.data.ctrl[2] = max(-0.28, -0.19 - 0.04 * (h_err - 0.85))
            elif abs(hdg_err_tgt) > 0.42 and airspeed < 7.3 and agl > 2.0:
                # Hold crisp airspeed margin while banking onto target heading in AIR_SOAR
                self.data.ctrl[2] = -0.17
            elif in_final and dist < 36.0 and airspeed > 5.8 and h_above < 4.5 and agl > 1.05:
                # Bleed excess final approach speed softly toward ~5.8..6.5 m/s before flare point (without triggering AIR_FLAP <= +0.145)
                self.data.ctrl[2] = max(-0.06, min(+0.145, +0.03 + 0.055 * (airspeed - 5.8) - 0.07 * max(0.0, h_err)))
            elif h_err > 0.60 and h_above > 1.8 and dist > 11.0 and abs(hdg_err_tgt) < 0.45 and airspeed < 9.5:
                self.data.ctrl[2] = max(-0.195, min(-0.08, -0.12 - 0.07 * h_err))
            elif h_err > 0.25 and airspeed < 9.5:
                self.data.ctrl[2] = max(-0.20, min(-0.06, -0.07 - 0.13 * h_err))
            else:
                self.data.ctrl[2] = max(-0.19, min(-0.03, -0.05 - 0.06 * max(0.0, h_err)))

    def step(
        self,
        cmd_throttle: float | None = None,
        cmd_turn: float | None = None,
        cmd_pitch: float | None = None,
        ridge_wind_mps: float | None = None,
        fold_override: float | None = None,
        ground_wing_mode: bool | None = None,
        aero_div: int = 1,
        skip_wingspan: bool = False,
        c_substeps: int = 1,
    ) -> Stage4Telemetry:
        if ground_wing_mode is not None:
            self.set_ground_wing_mode(ground_wing_mode)
        if cmd_throttle is not None:
            self.data.ctrl[0] = max(0.0, min(1.0, float(cmd_throttle)))
        if cmd_turn is not None:
            self.data.ctrl[1] = max(-1.0, min(1.0, float(cmd_turn)))
        if cmd_pitch is not None:
            self.data.ctrl[2] = max(-1.0, min(1.0, float(cmd_pitch)))
        if ridge_wind_mps is not None:
            self.data.ctrl[3] = max(0.0, min(8.0, float(ridge_wind_mps)))
        if fold_override is not None:
            self._manual_fold_override = max(0.0, min(1.0, float(fold_override)))

        if self._al_active and cmd_throttle is None and cmd_turn is None and cmd_pitch is None and fold_override is None:
            self._step_autoland()
        elif self._ground_takeoff_active and cmd_throttle is None and cmd_pitch is None and fold_override is None:
            self._step_wing_takeoff()

        thr_cmd = float(self.data.ctrl[0])
        steer_cmd = float(self.data.ctrl[1])
        pitch_cmd = float(self.data.ctrl[2])
        ridge_w = float(self.data.ctrl[3])
        dt_step = self.dt * max(1, int(c_substeps))

        pos_w = self.data.xpos[self.id_airframe].copy()
        vel_w = self.data.qvel[self.d_root:self.d_root + 3].copy()
        r_body = self.data.xmat[self.id_airframe].reshape(3, 3)
        roll_true, pitch_up_true, yaw = _quat_to_euler_xyz(self.data.xquat[self.id_airframe])
        vel_body = r_body.T @ vel_w
        flap_hz_est = abs(float(self.data.qvel[self.d_crk_l])) / (2.0 * math.pi)
        roll_imu, pitch_up_imu, roll_rate, pitch_rate, yaw_rate = self._update_imu(dt_step, flap_hz_est, float(np.linalg.norm(vel_w)))
        omega_body = np.array([roll_rate, pitch_rate, yaw_rate], dtype=float)
        roll, pitch_up = roll_imu, pitch_up_imu
        pitch_rate_wb = float(self._imu_gyro_wb[1])
        roll_rate_wb = float(self._imu_gyro_wb[0])
        touch_total = self._imu_touch_l + self._imu_touch_r

        ground_z = self.env.surface_height_m(float(pos_w[0]), float(pos_w[1]))
        agl = max(0.0, float(pos_w[2]) - ground_z)
        fl_pos = self.data.xpos[self.id_foot_l]
        fr_pos = self.data.xpos[self.id_foot_r]
        gz_l = max(
            self.env.surface_height_m(float(fl_pos[0]), float(fl_pos[1])),
            self.env.surface_height_m(float(fl_pos[0]) - 0.025, float(fl_pos[1])),
        )
        gz_r = max(
            self.env.surface_height_m(float(fr_pos[0]), float(fr_pos[1])),
            self.env.surface_height_m(float(fr_pos[0]) - 0.025, float(fr_pos[1])),
        )
        foot_l_agl = max(0.0, float(fl_pos[2]) - 0.0085 - gz_l)
        foot_r_agl = max(0.0, float(fr_pos[2]) - 0.0085 - gz_r)
        min_foot_agl = min(foot_l_agl, foot_r_agl)
        foot_body_agl = min(agl, max(0.0, float(pos_w[2]) - gz_l), max(0.0, float(pos_w[2]) - gz_r))
        on_ground = ((min_foot_agl < 0.032) or (touch_total > 1.2 and foot_body_agl < 0.25)) and (foot_body_agl < 0.44)
        if self._world_mode == "gimbal":
            on_ground = False

        # Calm air (0 m/s) by default; optional [T] west-facing Ridge Breeze (-ridge_w along X creates real cliff updraft)
        self.env.base_wind_enu = np.array([-ridge_w, 0.0, 0.0], dtype=float)
        # Continuous Dryden atmospheric gusts when turbulence > 0 (gently toggled in viewer with [G])
        self.env.step_turbulence(float(np.linalg.norm(vel_w)), dt_step)
        wind_enu = self.env.wind_velocity_enu(pos_w)
        vel_air_w = vel_w - wind_enu
        airspeed = float(np.linalg.norm(vel_air_w))
        vel_air_body = r_body.T @ vel_air_w
        ground_speed = float(np.linalg.norm(vel_w))
        rho = self.env.air_density_isa(float(pos_w[2]))

        grounded_crashed = False if self._world_mode == "gimbal" else ((abs(roll_true) > 0.92 or abs(pitch_up_true) > 0.92) and (agl < 0.24) and (airspeed < 2.8))
        sf = self.sensors.update(self.data, r_body_est=self._imu_rot_mat(), wind_enu=wind_enu)
        cliff_lip_ahead = on_ground and (sf.cliff_drop_m > 0.65) and (self._phase in ("WALK", "GROUND_WING")) and (thr_cmd >= 0.30)

        # State transitions
        if self._phase == "LAND_RUNOUT":
            self._mode_t += dt_step
            v_fwd_now = float(vel_body[0])
            if grounded_crashed:
                self._phase = "STAND"
                self._mode_t = 0.0
                self._walk_blend = 0.0
                self._gait_phi = 0.0
            elif (
                abs(v_fwd_now) < 0.28
                and abs(float(vel_w[2])) < 0.28
                and abs(roll) < 0.22
                and abs(pitch_up) < (0.10 if self._al_active else 0.30)
                and abs(pitch_rate) < (0.25 if self._al_active else 0.55)
                and touch_total > 4.0
                and self._mode_t > (0.70 if self._al_active else 0.45)
            ) or self._mode_t > 1.55:
                if self._ground_flap_only and not self._ground_takeoff_active and not self._perch_req and not grounded_crashed:
                    self._phase = "GROUND_FLAP"
                else:
                    self._phase = "GROUND_WING" if (self._ground_wing_mode and not self._perch_req) else ("WALK" if thr_cmd >= 0.04 else "STAND")
                self._mode_t = 0.0
                self._walk_blend = 1.0 if self._phase == "WALK" else 0.0
                self._gait_phi = 0.0
                if self._al_active and self._phase == "STAND":
                    self._al_active = False
                    self._al_stage = "LANDED"
                    self._perch_req = False
                    self.data.ctrl[0] = 0.0
                    self.data.ctrl[1] = 0.0
                    self.data.ctrl[2] = 0.0
        elif self._phase in ("STAND", "WALK", "GROUND_WING", "GROUND_FLAP"):
            gathering_for_hop = (self._phase in ("WALK", "GROUND_WING")) and (airspeed < 1.8) and (self._walk_blend > 0.22)
            wing_liftoff = (
                self._ground_takeoff_active
                and self._phase == "GROUND_WING"
                and airspeed >= 4.35
                and (agl >= 0.30 or min_foot_agl > 0.035)
                and -0.10 < pitch_up < 0.38
            )
            if grounded_crashed:
                self._phase = "STAND"
                self._walk_blend = 0.0
                self._ground_flap_t = 0.0
                self._ground_stopping = False
                self._jump_req = False
                self._ground_takeoff_active = False
                self._ground_takeoff_stage = "OFF"
                self._set_takeoff_skim(False)
            elif wing_liftoff:
                # Genuine aerodynamic wing-thrust liftoff directly into climbing AIR_FLIGHT (ZERO catapult launch!)
                self._set_takeoff_skim(False)
                self._jump_power_takeoff = True
                self._phase = "AIR_FLIGHT"
                self._air_flap_latch = True
                self._leg_retract = 0.45  # brisk clear tuck at 5.4+ m/s liftoff so toes never brush runway
                self._yaw_hold = yaw
                self._pitch_int = 0.0
                self._mode_t = 0.0
                self._walk_blend = 0.0
                self._ground_stopping = False
                self._ground_flap_t = 0.0
            elif self._jump_req and on_ground and not gathering_for_hop:
                self._jump_power_takeoff = bool(airspeed >= 1.8 and (self._ground_wing_mode or pitch_cmd >= 0.15))
                self._phase = "CROUCH_PRELOAD"
                self._mode_t = 0.0
                self._walk_blend = 0.0
                self._ground_flap_t = 0.0
                self._jump_req = False
            elif (not on_ground) and (agl > 0.46 or min_foot_agl > 0.14) and ((not self._ground_takeoff_active) or airspeed >= 5.35 or agl > 0.65):
                # Walking off a cliff ledge uses the proven ledge-clearance wing opening (never immediate violent stroke on stone lip)
                self._set_takeoff_skim(False)
                self._jump_power_takeoff = bool(self._ground_takeoff_active)
                self._phase = "AIR_FLIGHT"
                self._air_flap_latch = thr_cmd >= 0.25 or pitch_cmd >= 0.0 or self._ground_wing_mode or self._ground_takeoff_active
                self._yaw_hold = yaw
                self._pitch_int = 0.0
                self._mode_t = 0.0
                self._walk_blend = 0.0
                self._ground_stopping = False
            elif self._ground_flap_only and not self._ground_takeoff_active:
                self._phase = "GROUND_FLAP"
                self._walk_blend = 0.0
                self._ground_stopping = False
                self._ground_flap_t = 0.0
            elif self._ground_wing_mode or self._ground_takeoff_active:
                if self._phase != "GROUND_WING":
                    self._walk_yaw_ref = yaw
                    self._walk_blend = 0.0
                    self._gait_phi = 0.0
                self._phase = "GROUND_WING"
                self._ground_stopping = False
                if thr_cmd >= 0.08:
                    self._ground_flap_t += dt_step
                    # Sprint catapult applies only in manual GROUND_WING (Natural Wing Takeoff rolls purely until wing lift >= weight!)
                    if (not self._ground_takeoff_active) and (thr_cmd >= 0.72 and airspeed >= 3.2 and self._ground_flap_t >= 0.45) and not cliff_lip_ahead and abs(roll) < 0.20 and abs(pitch_up) < 0.18:
                        self._jump_power_takeoff = True
                        self._phase = "CROUCH_PRELOAD"
                        self._mode_t = 0.0
                        self._ground_flap_t = 0.0
                else:
                    self._ground_flap_t = max(0.0, self._ground_flap_t - 2.0 * dt_step)
            elif thr_cmd >= 0.04 or abs(steer_cmd) > 0.14:
                if self._phase != "WALK":
                    if self._walk_blend < 0.05:
                        self._gait_phi = 0.0
                        self._walk_yaw_ref = yaw
                    self._mode_t = 0.0
                self._ground_stopping = False
                self._phase = "WALK"
            elif self._phase == "WALK":
                self._ground_stopping = True
                s_now = math.sin(self._gait_phi)
                if abs(s_now) < 0.25 and self._walk_blend < 0.08:
                    self._phase = "STAND"
                    self._walk_blend = 0.0
                    self._ground_stopping = False
            else:
                self._phase = "STAND"
                self._walk_blend = max(0.0, self._walk_blend - 4.0 * dt_step)
                self._ground_stopping = False
        elif self._phase == "CROUCH_PRELOAD":
            self._mode_t += dt_step
            crouch_wait = 0.045 if (self._ground_takeoff_active and self._ground_takeoff_stage == "CLIMB") else (0.11 if self._jump_power_takeoff else 0.09)
            if self._mode_t >= crouch_wait:
                self._phase = "CATAPULT_LAUNCH"
                self._mode_t = 0.0
        elif self._phase == "CATAPULT_LAUNCH":
            self._mode_t += dt_step
            cat_tmax = 0.18 if self._jump_power_takeoff else 0.12
            if (min_foot_agl > 0.048 and self._mode_t > 0.09) or self._mode_t >= cat_tmax:
                self._phase = "AIR_FLIGHT"
                self._air_flap_latch = True if self._jump_power_takeoff else (thr_cmd >= 0.45)
                self._yaw_hold = yaw
                self._pitch_int = 0.0
                self._mode_t = 0.0
        elif self._phase == "AIR_FLIGHT":
            self._mode_t += dt_step
            vz_now = float(vel_w[2])
            low_speed_hop_touchdown = (
                self._mode_t > (0.28 if self._jump_power_takeoff else 0.14)
                and airspeed < 4.5
                and (
                    (vz_now < -0.10 and (min_foot_agl < 0.085 or agl < 0.28) and agl < 0.42)
                    or ((not self._jump_power_takeoff) and on_ground and vz_now < 0.15)
                )
            )
            landing_contact = low_speed_hop_touchdown or (
                on_ground
                and self._mode_t > (0.55 if self._jump_power_takeoff else 0.35)
                and (
                    self._perch_req
                    or (airspeed < 5.0 and vz_now < 0.25)
                    or (min_foot_agl < 0.015 and vz_now < 0.30 and thr_cmd < 0.55)
                )
            )
            if landing_contact or grounded_crashed:
                v_fwd_td = float(vel_body[0])
                real_ground_hit = (touch_total > 0.8) or (min_foot_agl < 0.016)
                fast_approach = (v_fwd_td >= 1.25 and (not self._ground_wing_mode) and thr_cmd < 0.65) or (self._perch_req and v_fwd_td >= 1.0)
                if self._ground_takeoff_active and not grounded_crashed:
                    # During active aerodynamic takeoff climb, keep wings powering upward if wheels/feet briefly graze ground
                    if airspeed < 4.2 and abs(roll) < 0.45 and abs(pitch_up) < 0.45:
                        self._phase = "GROUND_WING"
                        self._gait_phi = 0.0
                        self._walk_blend = 0.0
                        self._mode_t = 0.0
                    elif abs(roll) >= 0.45 or abs(pitch_up) >= 0.45:
                        self._phase = "STAND"
                        self.cancel_wing_takeoff()
                elif (not real_ground_hit) and (not grounded_crashed) and fast_approach:
                    # Wait until actual sole/foot contact before terminating aerodynamic flight/flare!
                    pass
                elif fast_approach and (not grounded_crashed) and (real_ground_hit or self._mode_t > 0.25):
                    self._jump_power_takeoff = False
                    self._phase = "LAND_RUNOUT"
                    self._runout_v0 = max(0.8, min(5.0, v_fwd_td))
                    self._runout_yield = 0.0
                    self._walk_yaw_ref = yaw
                    self._gait_phi = 0.0
                    self._walk_blend = 1.0
                    self._mode_t = 0.0
                elif (
                    self._ground_wing_mode
                    and not grounded_crashed
                    and thr_cmd >= 0.72
                    and airspeed >= 3.2
                    and not self._perch_req
                    and not cliff_lip_ahead
                    and abs(roll) < 0.25
                    and pitch_up > -0.10
                ):
                    # True bird running-bound rebound when sufficient airspeed & upright attitude exist to keep climbing!
                    self._jump_power_takeoff = True
                    self._phase = "CROUCH_PRELOAD"
                    self._gait_phi = 0.0
                    self._walk_blend = 0.0
                    self._mode_t = 0.0
                elif self._ground_wing_mode and not self._perch_req and not grounded_crashed:
                    self._jump_power_takeoff = False
                    self._phase = "GROUND_WING"
                    self._gait_phi = 0.0
                    self._walk_blend = 0.0
                    self._mode_t = 0.0
                else:
                    self._jump_power_takeoff = False
                    self._phase = "STAND"
                    self._gait_phi = 0.0
                    self._walk_blend = 0.0
                    self._mode_t = 0.0

        # ==============================================================================
        # JOINT TARGETS (ZERO FAKE GROUND FORCES + CALMED TAIL + REAL FLIGHT CONTROL)
        # ==============================================================================
        p_feet_mid_w = 0.5 * (fl_pos + fr_pos)
        pitch_bal = max(-0.55, min(0.55, +0.78 * pitch_up - 0.14 * pitch_rate))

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
        cg_slide_cmd = 0.008
        fold_target_frac = 1.0
        fold_l_delta = 0.0
        fold_r_delta = 0.0
        crk_tgt = 0.20 if (self._phase in ("GROUND_WING", "GROUND_FLAP", "CROUCH_PRELOAD") or (self._al_active and self._air_submode == "AIR_FLARE")) else 1.65
        tw_l_cmd = tw_r_cmd = 0.0
        alula_cmd = 0.0
        tail_p_cmd = 0.10
        tail_y_cmd = 0.0
        tail_r_cmd = 0.0
        tail_s_cmd = 0.09

        alpha_tail_gnd = min(1.0, dt_step / 0.22)  # Calm ~0.22s low-pass on ground stops 0.1s jitter!

        self._set_takeoff_skim(bool(self._ground_takeoff_active and (self._phase == "GROUND_WING" or (self._phase == "AIR_FLIGHT" and agl < 0.65))))

        if self._phase == "STAND":
            self._leg_retract = max(0.0, self._leg_retract - 4.0 * dt_step)
            if grounded_crashed:
                fold_target_frac = 1.0
                mot_gov_thr = 0.0
            else:
                u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
                abd_l = max(-0.28, min(0.28, -0.05 + u_lat))
                abd_r = max(-0.28, min(0.28, +0.05 + u_lat))
                x_stand_cp = max(-0.045, min(0.045, +0.055 * float(vel_body[0])))
                cg_slide_cmd = +0.014 if pitch_up > 0.04 else (-0.010 if pitch_up < -0.06 else +0.008)
                hip_l, knee_l, ank_l = self._solve_2link_ik(-0.005 + x_stand_cp - 0.048 * pitch_bal, 0.135, 0.90 * pitch_bal)
                hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                foot_l = foot_r = max(-0.42, min(0.36, -0.05 + 1.25 * pitch_bal - 0.18 * pitch_rate))
                toe_cmd = 0.85 if self._perch_req else 0.0
                fold_target_frac = 1.0

                t_raw = np.array([
                    max(-0.18, min(0.18, -0.25 * roll)),
                    max(-0.35, min(0.30, +0.12 + 0.35 * min(0.12, pitch_up) - 0.50 * max(0.0, pitch_up - 0.12))),
                    max(-0.22, min(0.22, +0.15 * steer_cmd)),
                    0.08,
                ], dtype=float)
                self._tail_filt += alpha_tail_gnd * (t_raw - self._tail_filt)
                tail_r_cmd, tail_p_cmd, tail_y_cmd, tail_s_cmd = (float(x) for x in self._tail_filt)

        elif self._phase == "GROUND_FLAP":
            # Pure stationary wing-flapping on land: feet stay planted in balanced stance, ZERO walking gait!
            self._leg_retract = 0.0
            self._walk_blend = 0.0
            self._mode_t += dt_step
            if grounded_crashed:
                fold_target_frac = 1.0
                mot_gov_thr = 0.0
            else:
                fdot_gwl = float(self.data.qvel[self.d_rck_l])
                fdot_gwr = float(self.data.qvel[self.d_rck_r])
                up_gwl = max(0.0, min(1.0, (fdot_gwl - 0.22) / 4.2))
                up_gwr = max(0.0, min(1.0, (fdot_gwr - 0.22) / 4.2))
                fold_target_frac = 0.16
                fold_l_delta += 0.56 * up_gwl
                fold_r_delta += 0.56 * up_gwr
                mot_gov_thr = max(0.28, min(0.86, thr_cmd)) if (thr_cmd >= 0.04 and -0.22 < pitch_up < 0.28) else 0.0
                alula_cmd = 0.38 if thr_cmd >= 0.15 else 0.12
                fdot_gw = 0.5 * (fdot_gwl + fdot_gwr)
                tw_l_cmd = tw_r_cmd = max(-0.14, min(0.20, +0.06 + 0.015 * fdot_gw))
                u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
                abd_l = max(-0.28, min(0.28, -0.06 + u_lat))
                abd_r = max(-0.28, min(0.28, +0.06 + u_lat))
                x_stand_cp = max(-0.045, min(0.055, +0.065 * float(vel_body[0])))
                cg_slide_cmd = +0.014 if pitch_up > 0.04 else (-0.012 if pitch_up < -0.05 else +0.010)
                hip_l, knee_l, ank_l = self._solve_2link_ik(-0.005 + x_stand_cp - 0.048 * pitch_bal, 0.135, 0.90 * pitch_bal)
                hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                foot_l = foot_r = max(-0.42, min(0.36, -0.05 + 1.25 * pitch_bal - 0.18 * pitch_rate))
                toe_cmd = 0.0
                tail_r_cmd = max(-0.35, min(0.35, -0.75 * roll - 0.20 * roll_rate))
                tail_p_cmd = max(-0.30, min(0.35, +0.12 - 0.65 * pitch_up))
                tail_y_cmd = max(-0.22, min(0.22, +0.18 * steer_cmd))
                tail_s_cmd = 0.28

        elif self._phase in ("WALK", "GROUND_WING"):
            self._leg_retract = max(0.0, self._leg_retract - 4.0 * dt_step)
            self._mode_t += dt_step
            is_gw = (self._phase == "GROUND_WING")
            if is_gw:
                self._ground_stopping = bool(self._jump_req and airspeed < 1.8)
                if self._ground_stopping or (thr_cmd < 0.04 and abs(steer_cmd) <= 0.14):
                    self._walk_blend = max(0.0, self._walk_blend - 6.5 * dt_step)
                else:
                    self._walk_blend = min(1.0, self._walk_blend + 4.8 * dt_step)
                # Asymmetric ground upstroke fold (0.36 open on downstroke, 0.80 fold on upstroke; wider 0.05..0.85 during Natural Wing Takeoff)
                fdot_gwl = float(self.data.qvel[self.d_rck_l])
                fdot_gwr = float(self.data.qvel[self.d_rck_r])
                up_gwl = max(0.0, min(1.0, (fdot_gwl - 0.25) / 4.2))
                up_gwr = max(0.0, min(1.0, (fdot_gwr - 0.25) / 4.2))
                if self._ground_takeoff_active:
                    spool = min(1.0, self._mode_t / 0.40)
                    fpred_l = fdot_gwl + 0.042 * float(self.data.qacc[self.d_rck_l])
                    fpred_r = fdot_gwr + 0.042 * float(self.data.qacc[self.d_rck_r])
                    up_gwl_to = max(0.0, min(1.0, (fpred_l + 0.25) / 2.2))
                    up_gwr_to = max(0.0, min(1.0, (fpred_r + 0.25) / 2.2))
                    fold_target_frac = 0.08
                    fold_l_delta += 0.84 * up_gwl_to
                    fold_r_delta += 0.84 * up_gwr_to
                    mot_gov_thr = (0.62 + 0.34 * spool) if (abs(roll) < 0.32 and -0.28 < pitch_up < 0.42) else 0.0
                    alula_cmd = 0.44
                    fdot_gw = 0.5 * (fdot_gwl + fdot_gwr)
                    tw_p_damp = max(-0.18, min(0.10, +0.06 - 0.85 * max(0.0, pitch_up - 0.10)))
                    tw_l_cmd = tw_r_cmd = max(-0.16, min(0.22, tw_p_damp + 0.014 * fdot_gw))
                    cg_slide_cmd = +0.014 if pitch_up > 0.12 else (-0.014 if pitch_up < -0.04 else -0.002)
                else:
                    fold_target_frac = 0.36
                    fold_l_delta += 0.44 * up_gwl
                    fold_r_delta += 0.44 * up_gwr
                    # Wing-spread run drives ~2.35..2.55 Hz calm flapping cleanly and ramps higher in breeze, pausing if pitching
                    mot_gov_thr = min(0.66, 0.34 + 0.05 * thr_cmd + 0.10 * airspeed) if (thr_cmd >= 0.04 and -0.15 < pitch_up < 0.22) else 0.0
                    alula_cmd = 0.42 if thr_cmd >= 0.25 else 0.14
                    fdot_gw = 0.5 * (fdot_gwl + fdot_gwr)
                    tw_l_cmd = tw_r_cmd = max(-0.14, min(0.20, +0.06 + 0.014 * fdot_gw))
                    cg_slide_cmd = +0.014 if pitch_up > 0.08 else ((-0.006 if airspeed >= 2.2 else +0.004) if thr_cmd >= 0.25 else 0.006)
            else:
                fold_target_frac = 1.0
                if self._ground_stopping or (self._jump_req and airspeed < 1.8):
                    self._walk_blend = max(0.0, self._walk_blend - 6.0 * dt_step)
                else:
                    self._walk_blend = min(1.0, self._walk_blend + 4.2 * dt_step)
                    if abs(steer_cmd) > 0.04:
                        self._walk_yaw_ref = yaw

            if is_gw and ((thr_cmd < 0.04 and abs(steer_cmd) <= 0.14) or self._ground_takeoff_active):
                # Balanced stance (or smooth low-drag takeoff roll during Natural Wing Takeoff -> zero leg-trip!)
                self._walk_blend = 0.0
                u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
                abd_l = max(-0.28, min(0.28, -0.06 + u_lat))
                abd_r = max(-0.28, min(0.28, +0.06 + u_lat))
                if self._ground_takeoff_active:
                    x_stand_cp = max(-0.024, min(0.018, -0.008 - 0.052 * pitch_bal))
                    hip_l, knee_l, ank_l = self._solve_2link_ik(x_stand_cp, 0.134, 0.90 * pitch_bal)
                    hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                    foot_l = foot_r = max(-0.40, min(0.36, -0.04 + 1.20 * pitch_bal - 0.18 * pitch_rate))
                    tail_r_cmd = max(-0.45, min(0.45, -1.15 * roll - 0.30 * roll_rate))
                    p_rot = +0.05 if airspeed >= 4.2 else +0.03
                    tail_p_cmd = max(-0.42, min(0.48, +0.14 + 1.55 * (p_rot - pitch_up) - 0.32 * pitch_rate))
                    tail_y_cmd = max(-0.32, min(0.32, +0.28 * steer_cmd))
                    tail_s_cmd = 0.38
                else:
                    x_stand_cp = max(-0.025, min(0.025, +0.055 * float(vel_body[0])))
                    hip_l, knee_l, ank_l = self._solve_2link_ik(-0.005 + x_stand_cp - 0.048 * pitch_bal, 0.135, 0.90 * pitch_bal)
                    hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                    foot_l = foot_r = -0.05 + 1.05 * pitch_bal
                    tail_r_cmd = max(-0.28, min(0.28, -0.45 * roll))
                    tail_p_cmd = max(-0.25, min(0.35, +0.14 + 0.45 * pitch_up))
                    tail_y_cmd = max(-0.25, min(0.25, +0.18 * steer_cmd))
                    tail_s_cmd = 0.28
            else:
                thr_eff = min(1.0, max(0.0, thr_cmd)) if thr_cmd >= 0.04 else 0.0
                # Brisk reachable takeoff sprint stride when GROUND_WING; steady balanced stride in normal WALK
                gait_hz = (2.40 + 0.55 * thr_eff) if is_gw else (2.45 + 0.45 * thr_eff)
                s_pre = math.sin(self._gait_phi)
                tilt_mag = max(abs(roll), abs(pitch_up))
                self._gait_phi = (self._gait_phi + 2.0 * math.pi * gait_hz * dt_step) % (2.0 * math.pi)
                ramp = self._walk_blend

                s_ph = math.sin(self._gait_phi)
                sw_l_raw = max(0.0, (s_ph - 0.22) / 0.78)
                sw_r_raw = max(0.0, (-s_ph - 0.22) / 0.78)
                w_st_l = 1.0 - min(1.0, 2.5 * sw_l_raw)
                w_st_r = 1.0 - min(1.0, 2.5 * sw_r_raw)
                w_tot = max(0.01, w_st_l + w_st_r)
                p_sup_w = (w_st_l * fl_pos + w_st_r * fr_pos) / w_tot

                self._steer_filt += max(-8.5 * dt_step, min(8.5 * dt_step, steer_cmd - self._steer_filt))
                reversing_turn = abs(steer_cmd - self._steer_filt) > 0.35
                yaw_err = math.atan2(math.sin(yaw - self._walk_yaw_ref), math.cos(yaw - self._walk_yaw_ref))
                if abs(steer_cmd) > 0.04 or abs(self._steer_filt) > 0.04:
                    self._walk_yaw_ref = yaw
                    turn_cmd = 0.55 * self._steer_filt
                else:
                    turn_cmd = max(-0.75, min(0.75, +4.2 * yaw_err + 0.85 * float(omega_body[2])))

                v_fwd_tgt = (min(0.58, 0.62 * thr_eff) if is_gw else min(0.50, 0.575 * thr_eff)) * ramp * (0.65 if reversing_turn else 1.0)
                vx_err = float(vel_body[0]) - v_fwd_tgt
                x_cp = max(-0.015 if is_gw else -0.025, min(0.028, (+0.005 if is_gw else 0.0) + 0.068 * vx_err))
                stride_max = 0.058 if is_gw else 0.0560
                stride_base = min(stride_max, (0.015 + 0.048 * thr_eff) if is_gw else (0.01445 + 0.051 * thr_eff)) * ramp * (0.65 if reversing_turn else 1.0)
                if thr_eff < 0.04 and abs(steer_cmd) > 0.14:
                    stride_base = max(stride_base, 0.014 * ramp)
                if float(vel_body[0]) > (0.85 if is_gw else 0.54):
                    stride_base *= max(0.35, 1.0 - 1.4 * (float(vel_body[0]) - (0.85 if is_gw else 0.54)))
                if tilt_mag > 0.18:
                    stride_base *= 0.45

                inward_bias = 0.072 * ramp
                y_cop_shift = (-0.011 * s_ph - 0.007 * self._steer_filt) * ramp
                u_lat = _lat_ctrl(p_sup_w, y_cop_shift)

                stride_l = stride_base * max(0.90, min(1.10, 1.0 + 0.06 * turn_cmd))
                stride_r = stride_base * max(0.90, min(1.10, 1.0 - 0.06 * turn_cmd))
                hip_yaw_l = max(-0.16, min(0.16, (+0.20 * w_st_l - 0.18 * sw_l_raw) * turn_cmd * ramp))
                hip_yaw_r = max(-0.16, min(0.16, (+0.20 * w_st_r - 0.18 * sw_r_raw) * turn_cmd * ramp))

                def _leg_traj(phi: float, stride: float) -> tuple[float, float, float, float]:
                    sw = max(0.0, (math.sin(phi) - 0.22) / 0.78)
                    lift = 0.025 * (sw ** 0.70) * max(0.85, ramp)
                    x_t = -0.006 + x_cp - stride * math.cos(phi) + 0.026 * pitch_bal
                    z_drop = 0.132 - lift
                    h_a, k_a, an_a = self._solve_2link_ik(x_t, z_drop, 0.68 * pitch_bal)
                    ft_a = -0.05 + 0.75 * pitch_bal + 0.24 * sw
                    return h_a, k_a, an_a, ft_a

                hip_l, knee_l, ank_l, foot_l = _leg_traj(self._gait_phi, stride_l)
                hip_r, knee_r, ank_r, foot_r = _leg_traj(self._gait_phi + math.pi, stride_r)
                if abs(pitch_up) > 0.14 or abs(roll) > 0.22:
                    # True Capture-Point Stumble Catch: step feet INTO fall direction (-pitch_bal -> +X on nose-down!) + CG shift
                    fold_target_frac = 0.92
                    fold_l_delta = fold_r_delta = 0.0
                    mot_gov_thr = 0.0
                    cg_slide_cmd = -0.014 if pitch_up < -0.10 else (+0.014 if pitch_up > 0.10 else cg_slide_cmd)
                    u_st = _lat_ctrl(p_feet_mid_w, 0.0)
                    abd_l = max(-0.36, min(0.36, -0.06 + 1.25 * u_st))
                    abd_r = max(-0.36, min(0.36, +0.06 + 1.25 * u_st))
                    x_stb = max(-0.042, min(0.056, -0.004 - 0.085 * pitch_bal + 0.032 * max(0.0, float(vel_body[0]))))
                    hip_l, knee_l, ank_l = self._solve_2link_ik(x_stb, 0.132, 0.55 * pitch_bal)
                    hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                    foot_l = foot_r = max(-0.38, min(0.06, -0.05 + 1.05 * pitch_bal)) - 0.55 * max(0.0, pitch_up - 0.08)
                else:
                    capt = max(-0.22, min(0.22, +0.52 * float(vel_body[1]) - 0.34 * roll))
                    abd_l = max(-0.28, min(0.28, w_st_l * (-inward_bias + u_lat) + (1.0 - w_st_l) * (-inward_bias + 0.04 + capt)))
                    abd_r = max(-0.28, min(0.28, w_st_r * (+inward_bias + u_lat) + (1.0 - w_st_r) * (+inward_bias - 0.04 + capt)))

                if is_gw:
                    tail_r_cmd = max(-0.45, min(0.45, -1.15 * roll - 0.30 * roll_rate))
                    tail_p_cmd = max(-0.40, min(0.48, +0.16 + 0.95 * (0.04 - pitch_up)))
                    tail_y_cmd = max(-0.32, min(0.32, +0.28 * turn_cmd))
                    tail_s_cmd = 0.38
                else:
                    t_raw = np.array([
                        max(-0.20, min(0.20, -0.25 * roll + 0.12 * steer_cmd)),
                        max(-0.20, min(0.32, +0.14 + 0.30 * pitch_up)),
                        max(-0.28, min(0.28, +0.24 * steer_cmd - 0.04 * s_ph * ramp)),
                        max(0.07, min(0.22, 0.09 + 0.11 * abs(steer_cmd))),
                    ], dtype=float)
                    self._tail_filt += alpha_tail_gnd * (t_raw - self._tail_filt)
                    tail_r_cmd, tail_p_cmd, tail_y_cmd, tail_s_cmd = (float(x) for x in self._tail_filt)

        elif self._phase == "LAND_RUNOUT":
            self._leg_retract = 0.0
            mot_gov_thr = 0.0
            v_fwd_ro = max(0.0, float(vel_body[0]))
            # Keep wings flared open during high-speed (>1.4 m/s) run-out for real aerodynamic braking & pitch damping, then tuck smoothly
            fold_target_frac = 0.16 if v_fwd_ro > 1.2 else (0.94 - 0.78 * max(0.0, (v_fwd_ro - 0.5) / 0.7))
            alula_cmd = 0.42 if v_fwd_ro > 1.0 else 0.0
            tw_l_cmd = tw_r_cmd = max(-0.10, min(0.18, +0.12 - 0.25 * pitch_bal)) if v_fwd_ro > 1.2 else 0.0
            tail_s_cmd = 0.54 if v_fwd_ro > 0.5 else 0.16
            tail_p_cmd = max(-0.42, min(0.32, +0.12 - 0.95 * pitch_up + 0.25 * pitch_rate)) if v_fwd_ro > 0.5 else (+0.10 - 0.35 * max(0.0, pitch_up - 0.15))
            tail_r_cmd = max(-0.48, min(0.48, -1.15 * roll - 0.28 * roll_rate))
            cg_slide_cmd = +0.014 if pitch_up > 0.10 else (-0.014 if (v_fwd_ro > 0.40 or pitch_up < -0.05) else +0.008)
            toe_cmd = 0.0

            # Continuous symmetric crouch-to-stand landing brake with rate-limited knee extension (no hop-back catapult!)
            w_st_l = w_st_r = 1.0
            sw_l = sw_r = 0.0
            p_sup_w = p_feet_mid_w
            v_x_signed = float(vel_body[0])
            crouch_tgt = 0.056 * max(0.0, min(1.0, (abs(v_x_signed) - 0.15) / 0.90))
            if self._mode_t < 0.02 and crouch_tgt > self._runout_yield:
                self._runout_yield = crouch_tgt
            elif crouch_tgt > self._runout_yield:
                self._runout_yield += (dt_step / (dt_step + 0.022)) * (crouch_tgt - self._runout_yield)
            else:
                self._runout_yield = max(crouch_tgt, self._runout_yield - 0.065 * dt_step)
            s_stop = max(0.0, min(1.0, 1.0 - self._runout_yield / 0.056))
            v_toe_rel = v_fwd_ro * max(0.0, min(1.0, (0.10 - pitch_up) / 0.08))
            ft_hi = 0.55 if (pitch_up > 0.04 or v_fwd_ro > 2.2) else 0.08
            if self._al_active and v_fwd_ro < 2.25:
                # Cushioned low-speed Auto-Land capture: compliant knee yield absorbs bounce + gentle aft balance only after settled <1.1 m/s
                x_w_fwd = max(-0.04, min(0.115, +0.036 * v_x_signed - 0.175 * min(0.0, pitch_bal)))
                if pitch_up > 0.26:
                    s_back = max(0.0, min(1.0, (1.1 - v_x_signed) / 0.7))
                    x_w_fwd = (1.0 - s_back) * x_w_fwd + s_back * min(x_w_fwd, -0.028 * min(1.0, (pitch_up - 0.22) / 0.20))
                x_w = max(-0.055, min(0.125, x_w_fwd))
                x_t = max(-0.055, min(0.125, x_w * math.cos(pitch_up) - 0.195 * min(0.0, math.sin(pitch_up))))
                s_stand = max(0.0, min(1.0, (0.45 - abs(v_x_signed)) / 0.35))
                z_d = (1.0 - s_stand) * max(0.088, 0.118 - 0.45 * self._runout_yield) + s_stand * 0.134
                hip_l, knee_l, ank_l = self._solve_2link_ik(x_t, z_d, 0.90 * pitch_bal)
                hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                ft_cmd = max(-0.35, min(0.35, -0.05 + 1.2 * pitch_bal - 0.18 * pitch_rate))
            else:
                x_w_fwd = (-0.005 * s_stop + 0.004 * (1.0 - s_stop)) + min(0.115, 0.042 * max(0.0, v_x_signed)) + 0.045 * min(0.0, v_x_signed) - 0.20 * pitch_bal
                if pitch_up > 0.14:
                    # Never pull feet aft behind CoM while still moving forward > 2.2 m/s (prevents nose-down face-plant on flared touchdown!)
                    s_back = max(0.0, min(1.0, (2.2 - v_x_signed) / 0.8))
                    x_w_fwd = (1.0 - s_back) * x_w_fwd + s_back * min(x_w_fwd, -0.045 * min(1.0, (pitch_up - 0.12) / 0.20))
                x_w = max(-0.055, min(0.125, x_w_fwd))
                x_t = max(-0.055, min(0.125, x_w * math.cos(pitch_up) - 0.195 * min(0.0, math.sin(pitch_up))))
                z_d = max(0.076, 0.134 - self._runout_yield)
                hip_l, knee_l, ank_l = self._solve_2link_ik(x_t, z_d, 0.90 * pitch_bal)
                hip_r, knee_r, ank_r = hip_l, knee_l, ank_l
                toe_clear = +0.26 * max(0.0, min(1.5, v_fwd_ro - 2.3))
                ft_cmd = max(-0.48, min(ft_hi, -0.05 + 2.2 * pitch_up - 0.22 * pitch_rate - 0.10 * v_toe_rel + toe_clear))
            foot_l = foot_r = ft_cmd
            u_lat_ro = max(-0.34, min(0.34, _lat_ctrl(p_sup_w, 0.0)))
            abd_l = max(-0.38, min(0.38, -0.06 + u_lat_ro))
            abd_r = max(-0.38, min(0.38, +0.06 + u_lat_ro))
            hip_yaw_l = hip_yaw_r = 0.0

        elif self._phase == "CROUCH_PRELOAD":
            self._leg_retract = 0.0
            u_lat = _lat_ctrl(p_feet_mid_w, 0.0)
            abd_l = max(-0.30, min(0.30, +0.06 + u_lat))
            abd_r = max(-0.30, min(0.30, -0.06 + u_lat))
            if self._jump_power_takeoff:
                # Deep elastic crouch slightly aft of CoM (balanced via +pitch_bal) + continuous flapping during wing takeoff
                c_x = (+0.008 * min(3.0, airspeed) + 0.048 * pitch_bal) if self._ground_takeoff_active else (-0.006 + 0.042 * pitch_bal)
                h_c, k_c, an_c = self._solve_2link_ik(c_x, 0.090, 0.70 * pitch_bal + 0.04)
                hip_l = hip_r = h_c
                knee_l = knee_r = k_c
                ank_l = ank_r = an_c
                foot_l = foot_r = -0.06 + 0.90 * pitch_bal
                fold_target_frac = 0.22 if self._ground_takeoff_active else 0.42
                mot_gov_thr = 0.80 if self._ground_takeoff_active else 0.45
                cg_slide_cmd = +0.004
            else:
                x_hop = max(-0.016, min(0.020, -0.004 + 0.016 * float(vel_body[0]) + 0.020 * pitch_bal))
                h_c, k_c, an_c = self._solve_2link_ik(x_hop, 0.100, +0.04 + 0.30 * pitch_bal)
                hip_l = hip_r = h_c
                knee_l = knee_r = k_c
                ank_l = ank_r = an_c
                foot_l = foot_r = -0.08 + 0.25 * pitch_bal
                fold_target_frac = 0.65
                mot_gov_thr = 0.0
            tail_s_cmd = 0.32
            tail_p_cmd = +0.14 if self._jump_power_takeoff else +0.04

        elif self._phase == "CATAPULT_LAUNCH":
            self._leg_retract = 0.0
            if self._jump_power_takeoff:
                s_ext = max(0.0, min(1.0, self._mode_t / 0.11))
                # Sweep feet aft (-0.006 -> -0.032) + negative ankle plantar push (-0.18 * s_ext), centered under CoM during Wing Takeoff so multi-bound keeps upright!
                x_cat = (+0.004 + 0.012 * min(3.0, airspeed) * (1.0 - s_ext) + 0.045 * pitch_bal) if self._ground_takeoff_active else (-0.006 - 0.026 * s_ext + 0.024 * pitch_bal)
                h_e, k_e, an_e = self._solve_2link_ik(x_cat, 0.168 if self._ground_takeoff_active else 0.164, (-0.12 if self._ground_takeoff_active else -0.18) * s_ext + 0.45 * pitch_bal)
                hip_l = hip_r = h_e
                knee_l = knee_r = k_e
                ank_l = ank_r = an_e
                foot_l = foot_r = (-0.04 - 0.18 * s_ext + 0.55 * pitch_bal) if self._ground_takeoff_active else (-0.06 - 0.24 * s_ext + 0.30 * pitch_bal)
                fdot_cat = 0.5 * (float(self.data.qvel[self.d_rck_l]) + float(self.data.qvel[self.d_rck_r]))
                fold_target_frac = (0.10 if self._ground_takeoff_active else 0.28) if agl < 0.24 else (0.04 + 0.72 * max(0.0, min(1.0, (fdot_cat - 0.10) / 3.5)))
                mot_gov_thr = 0.96 if self._ground_takeoff_active else (min(0.96, 0.48 + 0.25 * airspeed) if airspeed < 1.8 else 0.96)
                tail_s_cmd = 0.44
                tail_p_cmd = +0.28
                cg_slide_cmd = -0.008
            else:
                # Crisp vertical hop without pitch kickback, then settle softly back onto feet
                h_e, k_e, an_e = self._solve_2link_ik(-0.002 + 0.015 * pitch_bal, 0.152, 0.25 * pitch_bal)
                hip_l = hip_r = h_e
                knee_l = knee_r = k_e
                ank_l = ank_r = an_e
                foot_l = foot_r = -0.05 + 0.25 * pitch_bal
                fold_target_frac = 0.72
                mot_gov_thr = 0.0
                tail_s_cmd = 0.22
                tail_p_cmd = +0.06
            toe_cmd = 0.05

        elif self._phase == "AIR_FLIGHT":
            vz = float(vel_w[2])
            u_body = float(vel_air_body[0])
            in_thermal = float(wind_enu[2]) >= 0.45

            if thr_cmd >= 0.45 or pitch_cmd > 0.20:
                self._air_flap_latch = True

            if self._perch_req or (agl < 1.15 and vz < -0.50 and self._mode_t > 0.55 and airspeed > 3.2 and thr_cmd < 0.40 and pitch_cmd >= -0.25):
                self._air_submode = "AIR_FLARE"
                # True E-Flap aerodynamic stall flare: motors 0 Hz (no forward thrust!), max span + positive wing twist + aft CG!
                self._leg_retract = max(0.0, self._leg_retract - 2.6 * dt_step)
                rt = self._leg_retract
                x_fwd_catch = 0.12 * max(-0.15, -pitch_up)
                x_fl_t = max(0.065, min(0.122, +0.055 + 0.020 * airspeed + x_fwd_catch - 0.05 * max(0.0, pitch_up - 0.18)))
                if self._al_active:
                    x_fl_t = max(0.068, min(0.105, 0.105 - 0.14 * max(0.0, pitch_up - 0.26)))
                z_fl_d = (0.122 if agl < 0.75 else 0.115) if self._al_active else 0.110
                h_fl, k_fl, an_fl = self._solve_2link_ik(x_fl_t, z_fl_d, 0.0)
                h_fr, k_fr, an_fr = h_fl, k_fl, an_fl
                hip_l = (1.0 - rt) * h_fl + rt * (-0.36)
                hip_r = (1.0 - rt) * h_fr + rt * (-0.36)
                knee_l = (1.0 - rt) * k_fl + rt * 2.26
                knee_r = (1.0 - rt) * k_fr + rt * 2.26
                ank_l = (1.0 - rt) * an_fl + rt * 1.66
                ank_r = (1.0 - rt) * an_fr + rt * 1.66
                ft_fl_open = -0.18 if self._al_active else -0.22
                foot_l = foot_r = (1.0 - rt) * ft_fl_open + rt * (-0.55)
                toe_cmd = 0.0 if (agl < 0.85 or not self._perch_req) else 0.30
                fold_target_frac = 0.02
                alula_cmd = 0.44
                cg_slide_cmd = -0.014
                if self._al_active:
                    # Two-stage eagle perch flare: 0 Hz level-skim decel from TDC (0.20 rad), then high-AoA (+30..+35 deg) cushion above 0.82 m
                    if airspeed < 4.65 and 0.82 <= agl < 1.65 and vz < -0.22 and pitch_up >= 0.30:
                        hz_des = max(3.6, min(5.20, 4.5 + 1.6 * (-0.30 - vz)))
                        mot_gov_thr = max(0.65, min(0.95, 0.02 + 0.98 * (hz_des - 1.20) / (5.45 - 1.20)))
                        fdot_l_f = float(self.data.qvel[self.d_rck_l])
                        fdot_r_f = float(self.data.qvel[self.d_rck_r])
                        fold_l_delta += 0.88 * max(0.0, min(1.0, (fdot_l_f - 0.15) / 3.8))
                        fold_r_delta += 0.88 * max(0.0, min(1.0, (fdot_r_f - 0.15) / 3.8))
                    else:
                        mot_gov_thr = 0.0
                else:
                    mot_gov_thr = 0.50 if (airspeed < 2.2 and agl > 0.75) else 0.0

                # Ramp twist boost cleanly as airspeed slows <6.2 m/s (prevents sudden +11.5 deg stall step at 7.5 m/s during final turns!)
                sym_fl_tw = (+0.20 * max(0.0, min(1.0, (6.2 - airspeed) / 1.5))) if self._al_active else 0.0
                roll_ctrl = max(-1.0, min(1.0, 3.2 * (0.0 - roll) - 0.65 * roll_rate))
                # Aerodynamic wing AoA = alpha_now + sym_fl_tw; positive twist torque below stall (<13.7 deg), zero in reversal band, mild post-stall
                alpha_now = math.atan2(-float(vel_air_body[2]), max(1.0, float(vel_air_body[0])))
                alpha_wing = alpha_now + sym_fl_tw
                if alpha_wing < 0.24:
                    stall_sign = +0.85
                elif alpha_wing < 0.28:
                    stall_sign = +0.85 * (1.0 - (alpha_wing - 0.24) / 0.04)
                else:
                    stall_sign = 0.0
                roll_tw = max(-0.14, min(0.14, 0.14 * stall_sign * roll_ctrl))
                fl_tgt = min(0.32, 0.18 + 0.025 * max(0.0, airspeed - 3.0))
                fl_gain = 3.6
                if self._al_active:
                    # Pitch up cleanly through +13 deg -> +34 deg as speed bleeds, while suppressing upward ballooning above 0.6 m AGL
                    s_slow = max(0.0, min(1.0, (7.6 - airspeed) / 3.2))
                    zoom_supp = 0.65 * max(0.0, vz - 0.05) if agl > 0.60 else 0.20 * max(0.0, vz - 0.15)
                    fl_tgt = 0.22 + 0.36 * s_slow - zoom_supp
                    fl_tgt = max(0.06, min(0.56, fl_tgt))
                    fl_gain = 4.8
                fl_err = max(-0.5, min(0.5, fl_tgt - pitch_up))
                fl_eff = max(-1.0, min(1.0, fl_gain * fl_err + 1.00 * pitch_rate))
                if not self._al_active:
                    sym_fl_tw = 0.10 * fl_eff
                # Tuck tail only below +30 deg during steep sink to prevent upward tail blowdown; reopen above +30 deg to cap pitch cleanly
                tail_s_cmd = (0.08 if (alpha_now > 0.52 and pitch_up < 0.52) else 0.56) if self._al_active else 0.56
                tail_p_cmd = max(-0.42, min(0.54, fl_eff if self._al_active else (0.50 * fl_eff)))
                tail_r_cmd = max(-0.62, min(0.62, +1.65 * (0.0 - roll) - 0.42 * roll_rate + 0.24 * steer_cmd))
                tail_y_cmd = +0.24 * steer_cmd
                tw_l_cmd = max(-0.22, min(0.22, sym_fl_tw + roll_tw))
                tw_r_cmd = max(-0.22, min(0.22, sym_fl_tw - roll_tw))
            else:
                if (airspeed < 2.8 and agl < 0.90) or (self._ground_takeoff_active and airspeed < 4.4 and vz < -0.15 and agl < 0.42):
                    # Keep legs balanced and slightly ahead of forward speed during low hop catch so touchdown stays dead upright
                    self._leg_retract = 0.0
                    fwd_leg = max(-0.08, min(0.28, +0.16 * float(vel_body[0])))
                    hip_l = hip_r = STAND_HIP_PITCH - 0.14 * pitch_up + fwd_leg
                    knee_l = knee_r = STAND_KNEE_PITCH
                    ank_l = ank_r = STAND_ANKLE_PITCH + 0.14 * pitch_up - 0.55 * fwd_leg
                    foot_l = foot_r = -0.05 + 0.85 * pitch_up
                    toe_cmd = 0.0
                else:
                    # Smooth leg tuck (~0.22 s during high-speed wing takeoff, ~0.40 s normal jump)
                    retract_rate = 4.5 if self._ground_takeoff_active else 2.5
                    self._leg_retract = min(1.0, self._leg_retract + retract_rate * dt_step)
                    rt = self._leg_retract
                    hip_l = hip_r = (1.0 - rt) * 0.15 + rt * (-0.36)
                    knee_l = knee_r = (1.0 - rt) * 0.65 + rt * 2.26
                    ank_l = ank_r = (1.0 - rt) * 0.15 + rt * 1.66
                    foot_l = foot_r = (1.0 - rt) * (-0.08) + rt * (-0.55)
                    toe_cmd = 0.95

                prev_submode = self._air_submode
                if self._swoop_req or pitch_cmd < -0.20:
                    self._air_submode = "AIR_SWOOP"
                    mot_gov_thr = 0.0
                    fold_target_frac = 0.50 if self._swoop_req else max(0.34, min(0.52, 0.34 + 0.18 * (-pitch_cmd)))
                    alula_cmd = 0.0
                    tail_s_cmd = 0.05 + 0.14 * abs(steer_cmd)
                elif (not self._jump_power_takeoff) and airspeed < 2.2 and agl < 1.2:
                    # Calm flat-ground hop: keep wings calmly tucked/braced until touchdown or clearing cliff ledge
                    self._air_submode = "AIR_SOAR"
                    mot_gov_thr = 0.0
                    fold_target_frac = 0.65
                    alula_cmd = 0.20
                    tail_s_cmd = 0.22
                elif (airspeed < 3.6) and (not self._jump_power_takeoff) and self._mode_t < ((0.12 if vel_w[2] > 0.6 else 0.16) if self._air_flap_latch else 0.70):
                    # Brief ledge-clearance wing open before driving full launch stroke
                    self._air_submode = "AIR_SOAR" if not self._air_flap_latch else "AIR_FLAP"
                    mot_gov_thr = 0.0
                    fold_target_frac = 0.26 if (self._mode_t < 0.10 and vel_w[2] <= 0.6) else 0.08
                    alula_cmd = 0.24
                    tail_s_cmd = 0.24
                elif (not self._air_flap_latch and pitch_cmd <= 0.15) or (thr_cmd < 0.12 and pitch_cmd <= 0.15 and not self._air_flap_latch):
                    self._air_submode = "AIR_SOAR"
                    mot_gov_thr = 0.0
                    fold_target_frac = 0.08 + 0.12 * abs(steer_cmd)
                    alula_cmd = 0.10 if in_thermal else 0.06
                    tail_s_cmd = 0.18 + 0.22 * abs(steer_cmd)
                else:
                    self._air_submode = "AIR_FLAP"
                    if prev_submode == "AIR_SWOOP":
                        # Clear nose-down swoop integrator memory right on pull-up!
                        self._pitch_int = max(0.0, self._pitch_int)
                    climb_thr = (0.92 + 0.08 * pitch_cmd) if (pitch_cmd > 0.15 or abs(roll) > 0.35 or abs(steer_cmd) > 0.35) else 0.0
                    low_spd_boost = 0.98 if (airspeed < 6.0 and agl < 10.0 and self._air_flap_latch) else 0.0
                    cruise_thr = max(0.78, thr_cmd) if (self._air_flap_latch and thr_cmd >= 0.12) else thr_cmd
                    mot_gov_thr = max(cruise_thr, climb_thr, low_spd_boost)
                    if self._ground_takeoff_active:
                        mot_gov_thr = max(mot_gov_thr, 0.78 if airspeed < 3.0 else 1.0)
                    elif airspeed < 3.6 and agl < 1.5:
                        mot_gov_thr = min(mot_gov_thr, 0.48 + 0.14 * airspeed)

                    # True Fan & Mulleners (2024) asymmetric upstroke fold; phase-lead during low-speed wing takeoff prevents negative upstroke suction
                    fdot_l = float(self.data.qvel[self.d_rck_l])
                    fdot_r = float(self.data.qvel[self.d_rck_r])
                    if self._ground_takeoff_active and airspeed < 7.5:
                        fp_l = fdot_l + 0.045 * float(self.data.qacc[self.d_rck_l])
                        fp_r = fdot_r + 0.045 * float(self.data.qacc[self.d_rck_r])
                        up_l = max(0.0, min(1.0, (fp_l + 0.25) / 2.2))
                        up_r = max(0.0, min(1.0, (fp_r + 0.25) / 2.2))
                        up_fold_amp = 0.88
                        agl_clear_fold = 0.04
                    else:
                        up_l = max(0.0, min(1.0, (fdot_l - 0.15) / 4.2))
                        up_r = max(0.0, min(1.0, (fdot_r - 0.15) / 4.2))
                        up_fold_amp = 0.88 if airspeed < 4.8 else (0.62 if (pitch_cmd > 0.15 or vz < -1.5) else 0.44)
                        agl_clear_fold = 0.24 * max(0.0, 0.55 - agl) / 0.55
                    fold_target_frac = max(agl_clear_fold, 0.02)
                    fold_l_delta += up_fold_amp * up_l
                    fold_r_delta += up_fold_amp * up_r
                    alula_cmd = 0.42 if (airspeed < 8.2 or pitch_cmd > 0.15 or vz < -1.2) else 0.10
                    tail_s_cmd = 0.22 + 0.28 * max(0.0, pitch_cmd) + (0.14 if vz < -1.8 else 0.0)

                # Coordinated Deep Eagle Bank + Inside-Wing Tuck & Functional Tail Turn
                if abs(steer_cmd) > 0.04 or self._yaw_hold is None:
                    self._yaw_hold = yaw
                yaw_hold_err = math.atan2(math.sin(yaw - self._yaw_hold), math.cos(yaw - self._yaw_hold))
                q_sched = max(0.50, min(1.0, (9.5 / max(airspeed, 6.0)) ** 1.3))
                if airspeed < 4.5 and self._mode_t < 0.45:
                    bank_tgt = 0.0  # Keep wings dead level right at liftoff/cliff exit
                elif abs(steer_cmd) > 0.04:
                    bank_lim = 0.42 + 0.36 * max(0.0, min(1.0, (airspeed - 5.0) / 3.5))
                    bank_tgt = bank_lim * steer_cmd
                else:
                    bank_tgt = max(-0.22, min(0.22, +0.55 * yaw_hold_err))

                # Inside-wing tuck during steep eagle turn (right turn +steer_cmd tucks right wing; disable asymmetric fold during autoland to prevent low-speed wing drop!)
                if (not self._al_active) and abs(steer_cmd) > 0.08 and airspeed >= 5.0 and self._air_submode in ("AIR_FLAP", "AIR_SOAR"):
                    tuck_turn = 0.24 * abs(steer_cmd)
                    if steer_cmd > 0.0:
                        fold_r_delta += tuck_turn
                    else:
                        fold_l_delta += tuck_turn

                roll_ctrl = max(-1.0, min(1.0, 4.2 * (bank_tgt - roll) - 1.15 * roll_rate))
                roll_diff_cmd = 0.26 * roll_ctrl
                tail_y_cmd = max(-0.40, min(0.40, +0.17 * q_sched * steer_cmd if abs(steer_cmd) > 0.04 else (+0.52 * yaw_hold_err + 0.35 * float(omega_body[2]))))
                tail_r_cmd = max(-0.62, min(0.62, +0.56 * q_sched * bank_tgt + 1.45 * (bank_tgt - roll) - 0.38 * roll_rate_wb))
                if self._air_submode != "AIR_SWOOP":
                    tail_s_cmd = max(tail_s_cmd, min(0.54, 0.14 + 0.36 * abs(steer_cmd) + 0.26 * max(0.0, pitch_cmd)))

                # Gravity-authentic Speed-Aware Pitch Trim + Real Steep Nose Dive + Fast Recovery Pull-Up
                speed_auth = max(0.0, min(1.0, (airspeed - 3.6) / 2.8))
                if agl < 3.0 and (self._jump_power_takeoff or thr_cmd >= 0.70):
                    dive_build = +0.04
                elif self._air_submode == "AIR_FLAP" and self._mode_t < 0.35 and airspeed < 4.0 and not self._jump_power_takeoff:
                    dive_build = +0.02
                else:
                    dive_build = -0.11 * max(0.0, 1.0 - airspeed / 5.6)
                turn_pitch_comp = +0.44 * min(0.85, abs(roll)) * speed_auth
                climb_scale = 0.18 if airspeed < 8.5 else 0.26
                if self._air_submode == "AIR_SWOOP":
                    dive_input = -0.92 if self._swoop_req else pitch_cmd
                    base_pitch = max(-0.95, -0.26 + 0.68 * dive_input)
                    if agl < 4.5 and self._world_mode != "gimbal":
                        pullup = max(0.0, (4.5 - agl) / 4.5)
                        base_pitch = max(base_pitch, -0.06 + 0.18 * pullup)
                elif self._air_submode == "AIR_SOAR":
                    base_pitch = dive_build + (-0.065 + 0.24 * pitch_cmd) * speed_auth + turn_pitch_comp
                else:
                    if self._ground_takeoff_active:
                        takeoff_alpha = +0.18 if airspeed < 4.5 else +0.24
                        dive_build = 0.0
                    else:
                        takeoff_alpha = +0.26 if (airspeed < 5.5 and agl < 4.5 and (self._jump_power_takeoff or thr_cmd >= 0.70)) else 0.06
                    recover_boost = +0.10 if (vz < -1.8 and (pitch_cmd > 0.10 or agl < 14.0)) else 0.0
                    base_pitch = dive_build + (takeoff_alpha + recover_boost + climb_scale * pitch_cmd) * max(0.75 if (self._jump_power_takeoff or agl < 6.0 or pitch_cmd > 0.15) else 0.0, speed_auth) + turn_pitch_comp
                    if pitch_up < -0.45 and self._air_submode == "AIR_FLAP":
                        base_pitch = max(base_pitch, +0.08)

                pitch_err = base_pitch - pitch_up - 0.022 * vz
                if airspeed >= 4.4 and self._air_submode != "AIR_SWOOP":
                    self._pitch_int = max(-0.26, min(0.26, self._pitch_int + pitch_err * dt_step))
                elif self._air_submode == "AIR_SWOOP":
                    self._pitch_int *= max(0.0, 1.0 - 4.0 * dt_step)
                else:
                    self._pitch_int *= max(0.0, 1.0 - 3.0 * dt_step)
                if self._ground_takeoff_active:
                    self._pitch_int = max(0.0, self._pitch_int)
                kd_p = 0.72 if (pitch_cmd > 0.15 and pitch_up < -0.10) else (1.05 if airspeed < 6.0 else 0.85)
                pr_use = (0.45 * pitch_rate + 0.55 * pitch_rate_wb) if self._air_submode == "AIR_FLAP" else pitch_rate
                p_eff = max(-1.0, min(1.0, 3.6 * pitch_err + 2.2 * self._pitch_int + kd_p * pr_use))
                tail_p_cmd = max(-0.54, min(0.54, 0.52 * p_eff))
                if self._ground_takeoff_active and agl < 1.5 and pitch_up < 0.30:
                    tail_p_cmd = max(-0.08, tail_p_cmd)  # Prevent runway nose-down whip during climb-out
                cg_slide_cmd = max(-0.014, min(0.014, -0.014 * p_eff))
                # Phase-locked SmartBird active stroke twist: nose-down pronation on downstroke, wash-in vent on upstroke + smooth takeoff twist blend
                fdot_avg = 0.5 * (float(self.data.qvel[self.d_rck_l]) + float(self.data.qvel[self.d_rck_r]))
                if self._ground_takeoff_active:
                    low_spd_tw = +0.09 * max(0.0, min(1.0, (6.2 - airspeed) / 2.0))
                else:
                    low_spd_tw = +0.11 if (airspeed < 4.5 and self._air_submode == "AIR_FLAP") else 0.0
                stroke_tw = max(-0.08, min(0.11, +0.012 * fdot_avg)) if self._air_submode == "AIR_FLAP" else 0.0
                sym_tw = max(-0.18, min(0.18, 0.08 * p_eff + (0.04 if u_body > 5.0 else 0.0) + stroke_tw + low_spd_tw))
                roll_tw = max(-0.18, min(0.18, 0.20 * roll_ctrl))
                tw_l_cmd = max(-0.22, min(0.22, sym_tw + roll_tw))
                tw_r_cmd = max(-0.22, min(0.22, sym_tw - roll_tw))

        fold_auto_cap = 0.75 if self._phase == "AIR_FLIGHT" else 1.0
        fold_target_l = max(0.0, min(fold_auto_cap, fold_target_frac + fold_l_delta))
        fold_target_r = max(0.0, min(fold_auto_cap, fold_target_frac + fold_r_delta))
        if self._al_active and self._al_fold_spoil > 0.0 and self._phase == "AIR_FLIGHT" and self._air_submode == "AIR_SOAR":
            fold_target_l = min(0.55, fold_target_l + self._al_fold_spoil)
            fold_target_r = min(0.55, fold_target_r + self._al_fold_spoil)
        if self._manual_fold_override is not None:
            fold_target_l = fold_target_r = self._manual_fold_override

        # Write servo actuators
        self.data.ctrl[5] = cg_slide_cmd
        self.data.ctrl[6] = fold_target_l * SH_SWEEP_MAX_RAD
        self.data.ctrl[30] = fold_target_r * SH_SWEEP_MAX_RAD
        self.data.ctrl[7] = tw_l_cmd
        self.data.ctrl[8] = tw_r_cmd
        self.data.ctrl[9] = alula_cmd
        self.data.ctrl[10] = tail_p_cmd
        self.data.ctrl[11] = tail_y_cmd
        self.data.ctrl[12] = tail_s_cmd
        # ctrl[13] = Head_Pan (+Z yaw), ctrl[14] = Head_Tilt (-Y pitch: +q nose UP -> negate pitch_up to level horizon)
        self.data.ctrl[13] = max(-0.48, min(0.48, -0.26 * steer_cmd - 0.12 * float(omega_body[2])))
        self.data.ctrl[14] = max(-0.46, min(0.46, -0.82 * pitch_up + 0.06 * pitch_rate))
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

        # Dual X2830 flapping drive + 24-strip DeLaurier unsteady aero
        wm_l = float(self.data.qvel[self.d_mot_l])
        wm_r = float(self.data.qvel[self.d_mot_r])
        wc_l = float(sf.enc.get("enc_crk_vel_l", float(self.data.qvel[self.d_crk_l])))
        flap_hz = abs(wc_l) / (2.0 * math.pi)
        crk_l = float(sf.enc.get("enc_crk_l", float(self.data.qpos[self.q_crk_l])))
        crk_r = float(sf.enc.get("enc_crk_r", float(self.data.qpos[self.q_crk_r])))

        brake_l = brake_r = 0.0
        if mot_gov_thr < 0.02:
            thr_l = thr_r = 0.0
            # Gentle crank park (TDC 0.20 on ground, +4.7 deg 1.65 in soar)
            err_l = math.atan2(math.sin(crk_tgt - crk_l), math.cos(crk_tgt - crk_l))
            err_r = math.atan2(math.sin(crk_tgt - crk_r), math.cos(crk_tgt - crk_r))
            brake_l = max(-0.14, min(0.14, 0.095 * err_l - 0.0038 * wm_l))
            brake_r = max(-0.14, min(0.14, 0.095 * err_r - 0.0038 * wm_r))
        else:
            err_sync = math.atan2(math.sin(crk_l - crk_r), math.cos(crk_l - crk_r))
            # Keep phase-lock active so asymmetric wing hinge loads do not desync left/right 4-bar phases
            pll = max(-0.10, min(0.10, 0.16 * err_sync + 0.06 * roll_diff_cmd))
            max_hz = 5.45 if ((self._phase in ("CATAPULT_LAUNCH", "AIR_FLIGHT") and (pitch_cmd > 0.15 or mot_gov_thr > 0.88 or vz < -1.5 or self._jump_power_takeoff or (self._al_active and self._air_submode == "AIR_FLARE"))) or self._ground_takeoff_active) else 4.45
            hz_cmd = 1.20 + (max_hz - 1.20) * ((mot_gov_thr - 0.02) / 0.98)
            om_l = 24.0 * 2.0 * math.pi * max(0.5, hz_cmd * (1.0 + 0.18 * roll_diff_cmd))
            om_r = 24.0 * 2.0 * math.pi * max(0.5, hz_cmd * (1.0 - 0.18 * roll_diff_cmd))
            v_est = max(9.5, self.motor_l.last.bus_voltage_v)
            thr_l = max(0.02, min(1.0, (om_l * self.motor_l.ke) / v_est + 0.0036 * (om_l - wm_l) - pll))
            thr_r = max(0.02, min(1.0, (om_r * self.motor_r.ke) / v_est + 0.0036 * (om_r - wm_r) + pll))

        flap_l = math.radians(27.5) + float(self.data.qpos[self.q_rck_l])
        flap_r = math.radians(27.5) + float(self.data.qpos[self.q_rck_r])
        fold_frac_l_now = max(0.0, min(1.0, float(self.data.qpos[self.q_sh_l]) / SH_SWEEP_MAX_RAD))
        fold_frac_r_now = max(0.0, min(1.0, float(self.data.qpos[self.q_sh_r]) / SH_SWEEP_MAX_RAD))

        skip_ground_aero = skip_wingspan and (self._phase in ("STAND", "WALK", "CROUCH_PRELOAD")) and (self._last_aero is not None)
        if not skip_ground_aero and (self._last_aero is None or aero_div <= 1 or (self._aero_substep_idx % aero_div) == 0):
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
                twist_bias_rad=0.5 * (float(self.data.qpos[self.q_tw_l]) + float(self.data.qpos[self.q_tw_r])),
                feather_splay=0.82,
                alula_deploy=max(0.0, float(self.data.qpos[self.q_al_l]) / 0.44),
                tail_pitch_rad=float(self.data.qpos[self.q_tail_p]),
                tail_yaw_rad=float(self.data.qpos[self.q_tail_y]),
                tail_spread=max(0.0, min(1.0, float(self.data.qpos[self.q_tail_s]) / 0.40)),
                cg_slide_m=float(self.data.qpos[self.q_bat]),
                altitude_agl_m=agl,
                rho=rho,
                roll_twist_rad=0.5 * (float(self.data.qpos[self.q_tw_l]) - float(self.data.qpos[self.q_tw_r])),
                tail_roll_rad=float(self.data.qpos[self.q_tail_r]),
                fold_frac_r=fold_frac_r_now,
                leg_retract_frac=self._leg_retract,
            )
            self._last_aero = ao
        else:
            ao = self._last_aero
        self._aero_substep_idx += 1

        i_pack = self.motor_l.last.bus_current_a + self.motor_r.last.bus_current_a
        v_pack = max(8.5, self.motor_l.v_oc - i_pack * self.motor_l.r_int)
        tel_l = self.motor_l.step(thr_l, wm_l, external_load_nm=abs(float(ao.wing_torque_l_nm)) / 24.0, dt=dt_step, v_oc_override=v_pack)
        tel_r = self.motor_r.step(thr_r, wm_r, external_load_nm=abs(float(ao.wing_torque_r_nm)) / 24.0, dt=dt_step, v_oc_override=v_pack)

        gb_drag_l = -((1.0 - self.eta_gb) * abs(tel_l.torque_net_nm) + 2.5e-6 * wm_l) * math.tanh(wm_l / 15.0)
        gb_drag_r = -((1.0 - self.eta_gb) * abs(tel_r.torque_net_nm) + 2.5e-6 * wm_r) * math.tanh(wm_r / 15.0)

        self.data.qfrc_applied[:] = 0.0
        self.data.qfrc_applied[self.d_mot_l] = tel_l.torque_net_nm + gb_drag_l + brake_l
        self.data.qfrc_applied[self.d_mot_r] = tel_r.torque_net_nm + gb_drag_r + brake_r

        # Apply real distributed aerodynamic wrenches across wings, fuselage & tail whenever flapping, open, or airborne!
        if self._phase in ("CATAPULT_LAUNCH", "AIR_FLIGHT", "GROUND_WING", "GROUND_FLAP") or flap_hz > 0.35 or airspeed > 1.5:
            zeros3 = np.zeros(3, dtype=float)
            com_w = self.data.subtree_com[self.id_airframe]
            dx_bat = -(0.145 / self.aero.mass_kg) * float(self.data.qpos[self.q_bat])
            x_hb = (self.aero.com_x_ned - self.aero.x_hinge_ned) + dx_bat
            if ao.force_wing_l_body_n is not None and ao.torque_wing_l_hinge_nm is not None:
                pt_l = com_w + r_body @ np.array([x_hb, +self.aero.y_hinge, self.aero.com_z_ned])
                mujoco.mj_applyFT(
                    self.model,
                    self.data,
                    r_body @ ao.force_wing_l_body_n,
                    r_body @ ao.torque_wing_l_hinge_nm,
                    pt_l,
                    self.id_rck_l,
                    self.data.qfrc_applied,
                )
            if ao.force_wing_r_body_n is not None and ao.torque_wing_r_hinge_nm is not None:
                pt_r = com_w + r_body @ np.array([x_hb, -self.aero.y_hinge, self.aero.com_z_ned])
                mujoco.mj_applyFT(
                    self.model,
                    self.data,
                    r_body @ ao.force_wing_r_body_n,
                    r_body @ ao.torque_wing_r_hinge_nm,
                    pt_r,
                    self.id_rck_r,
                    self.data.qfrc_applied,
                )
            if ao.force_fuse_body_n is not None:
                mujoco.mj_applyFT(
                    self.model,
                    self.data,
                    r_body @ ao.force_fuse_body_n,
                    zeros3,
                    com_w,
                    self.id_airframe,
                    self.data.qfrc_applied,
                )
            if ao.force_tail_body_n is not None and ao.torque_tail_pivot_nm is not None:
                pos_tail_ac = com_w + r_body @ np.array([-self.aero.tail_arm - dx_bat, 0.0, 0.0])
                mujoco.mj_applyFT(
                    self.model,
                    self.data,
                    r_body @ ao.force_tail_body_n,
                    r_body @ np.array([float(ao.torque_tail_pivot_nm[0]), 0.0, 0.0]),
                    pos_tail_ac,
                    self.id_tail_gimbal,
                    self.data.qfrc_applied,
                )

        mujoco.mj_step(self.model, self.data, nstep=max(1, int(c_substeps)))
        self.data.qfrc_applied[:] = 0.0
        if skip_wingspan:
            return None

        p_con = self.data.xpos[self.id_con_l] + self.data.xmat[self.id_con_l].reshape(3, 3) @ np.array([0.0, 0.0, 0.065000])
        p_rck = self.data.xpos[self.id_rck_l] + self.data.xmat[self.id_rck_l].reshape(3, 3) @ np.array([0.0, -0.039916, -0.020779])
        pin_err_mm = float(np.linalg.norm(p_con - p_rck)) * 1e3

        pos_now = self.data.xpos[self.id_airframe].copy()
        vel_now = self.data.qvel[self.d_root:self.d_root + 3].copy()
        r_now, p_now, y_now = _quat_to_euler_xyz(self.data.xquat[self.id_airframe])
        g_now = self.env.surface_height_m(float(pos_now[0]), float(pos_now[1]))
        agl_now = max(0.0, float(pos_now[2]) - g_now)
        flz = max(0.0, float(self.data.xpos[self.id_foot_l][2]) - 0.0085 - g_now)
        frz = max(0.0, float(self.data.xpos[self.id_foot_r][2]) - 0.0085 - g_now)
        label = self._air_submode if self._phase == "AIR_FLIGHT" else self._phase

        return Stage4Telemetry(
            mode=label,
            lift_n=ao.lift_n,
            thrust_n=ao.thrust_n,
            drag_n=ao.drag_n,
            net_thrust_n=ao.net_thrust_n,
            pos_world=pos_now,
            vel_world=vel_now,
            airspeed_mps=airspeed,
            ground_speed_mps=float(np.linalg.norm(vel_now)),
            altitude_asl_m=float(pos_now[2]),
            altitude_agl_m=agl_now,
            foot_clearance_m=min(flz, frz),
            thermal_updraft_mps=float(wind_enu[2]),
            roll_deg=math.degrees(r_now),
            pitch_deg=math.degrees(p_now),
            yaw_deg=math.degrees(y_now),
            tail_roll_deg=math.degrees(float(self.data.qpos[self.q_tail_r])),
            tail_pitch_deg=math.degrees(float(self.data.qpos[self.q_tail_p])),
            tail_yaw_deg=math.degrees(float(self.data.qpos[self.q_tail_y])),
            tail_spread_pct=100.0 * max(0.0, min(1.0, float(self.data.qpos[self.q_tail_s]) / 0.42)),
            flap_hz=flap_hz,
            fold_pct=50.0 * (
                max(0.0, min(1.0, float(self.data.qpos[self.q_sh_l]) / SH_SWEEP_MAX_RAD))
                + max(0.0, min(1.0, float(self.data.qpos[self.q_sh_r]) / SH_SWEEP_MAX_RAD))
            ),
            wingspan_m=(0.0 if skip_wingspan else self._wingspan_m()),
            battery_slide_mm=float(self.data.qpos[self.q_bat]) * 1e3,
            pin_err_mm=pin_err_mm,
            aero=ao,
            motor_l_w=tel_l.elec_power_w,
            motor_r_w=tel_r.elec_power_w,
            bus_voltage_v=v_pack,
            ground_wing_mode=self._ground_wing_mode,
            ground_flap_only=self._ground_flap_only,
            takeoff_active=self._ground_takeoff_active,
            takeoff_stage=self._ground_takeoff_stage,
            swoop_active=(label == "AIR_SWOOP"),
            flare_active=(label == "AIR_FLARE"),
            imu_roll_deg=math.degrees(self._imu_roll),
            imu_pitch_deg=math.degrees(self._imu_pitch_up),
            touch_l_n=self._imu_touch_l,
            touch_r_n=self._imu_touch_r,
            world_mode=self._world_mode,
            autoland_active=self._al_active,
            autoland_stage=self._al_stage,
            autoland_target_x=float(self._al_target_xy[0]),
            autoland_target_y=float(self._al_target_xy[1]),
            autoland_target_z=float(self._al_target_z),
            autoland_dist_m=(
                math.hypot(float(self._al_target_xy[0]) - float(pos_now[0]), float(self._al_target_xy[1]) - float(pos_now[1]))
                if (self._al_active or self._al_stage == "LANDED")
                else 0.0
            ),
            lidar_agl_m=float(self.sensors.frame.lidar_agl_m),
            cliff_drop_m=float(self.sensors.frame.cliff_drop_m),
            pitot_airspeed_mps=float(self.sensors.frame.pitot_airspeed_mps),
            yaw_mag_deg=math.degrees(float(self.sensors.frame.yaw_mag_rad)),
            gnss_pos_m=(
                float(self.sensors.frame.gnss_pos_enu[0]),
                float(self.sensors.frame.gnss_pos_enu[1]),
                float(self.sensors.frame.gnss_pos_enu[2]),
            ),
        )

    def step_frame(self, substeps: int = 32, aero_div: int = 4) -> Stage4Telemetry:
        """Advance `substeps` (`0.5 ms` each) at full `2000 Hz` BLDC/MuJoCo rate with `aero_div` aero caching."""
        n_steps = max(1, int(substeps))
        adiv = max(1, int(aero_div))
        tel = None
        for idx in range(n_steps):
            tel = self.step(aero_div=adiv, skip_wingspan=(idx < n_steps - 1), c_substeps=1)
        assert tel is not None
        return tel
