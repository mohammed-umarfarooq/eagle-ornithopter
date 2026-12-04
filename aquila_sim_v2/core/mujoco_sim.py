"""500 Hz Closed-Loop MuJoCo + Unsteady Aero + Brushless Powertrain + Hfield Terrain Simulator."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import mujoco
import numpy as np
import yaml

from .aerodynamics import AeroOutput, UnsteadyOrnithopterAero
from .environment import EnvironmentModel
from .flight_controller import ActuatorTargets, FlightController, PilotCommand
from .powertrain import DualPowertrain


def quat_to_euler_zyx(q_wxyz: np.ndarray) -> tuple[float, float, float]:
    """Convert MuJoCo quaternion [w, x, y, z] to aerospace (roll, pitch_up, yaw)."""
    w, x, y, z = float(q_wxyz[0]), float(q_wxyz[1]), float(q_wxyz[2]), float(q_wxyz[3])
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)

    sinp = 2.0 * (w * y - z * x)
    sinp = max(-1.0, min(1.0, sinp))
    pitch_up = -math.asin(sinp)

    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    return roll, pitch_up, yaw


def euler_zyx_to_quat(roll: float, pitch_up: float, yaw: float) -> np.ndarray:
    """Convert (roll, pitch_up, yaw) to MuJoCo [w, x, y, z] quaternion."""
    pitch_mj = -pitch_up
    cr, sr = math.cos(0.5 * roll), math.sin(0.5 * roll)
    cp, sp = math.cos(0.5 * pitch_mj), math.sin(0.5 * pitch_mj)
    cy, sy = math.cos(0.5 * yaw), math.sin(0.5 * yaw)
    w = cr * cp * cy + sr * sp * sy
    x = sr * cp * cy - cr * sp * sy
    y = cr * sp * cy + sr * cp * sy
    z = cr * cp * sy - sr * sp * cy
    return np.array([w, x, y, z], dtype=float)


@dataclass
class SimStateSnapshot:
    """Full 60 Hz telemetry & animation state snapshot."""

    sim_time_s: float
    pos_enu_m: np.ndarray
    quat_wxyz: np.ndarray
    vel_enu_m_s: np.ndarray
    body_rates_rad_s: np.ndarray
    roll_deg: float
    pitch_deg: float
    yaw_deg: float
    airspeed_m_s: float
    altitude_agl_m: float
    climb_rate_m_s: float
    crank_l_rad: float
    crank_r_rad: float
    flap_l_rad: float
    flap_r_rad: float
    coupler_l_rad: float
    coupler_r_rad: float
    motor_rpm_l: float
    motor_rpm_r: float
    flap_freq_hz: float
    current_l_a: float
    current_r_a: float
    bus_voltage_v: float
    battery_soc: float
    elec_power_w: float
    mech_power_w: float
    lift_n: float
    thrust_n: float
    drag_n: float
    cl_effective: float
    cd_effective: float
    strouhal: float
    mean_aoa_deg: float
    wing_fold: float
    twist_bias_rad: float
    feather_splay: float
    alula_deploy: float
    tail_pitch_rad: float
    tail_yaw_rad: float
    tail_spread: float
    gear_deploy: float
    head_pitch_rad: float
    head_yaw_rad: float
    cg_slide_m: float
    updraft_m_s: float
    aero: AeroOutput


class AquilaMuJoCoSimulator:
    """
    500 Hz closed-loop MuJoCo multi-body simulator:
      - Dual brushless motor torque actuators -> 24:1 equality constraints -> Grashof 4-bar couplers -> wing hinges
      - Real 257x257 <hfield> alpine terrain & airfield obstacles + full airframe collisions
      - Physical sliding 145g LiPo pack + retracting landing talons + articulated head gimbal
    """

    def __init__(self, specs_path: Path | None = None, mjcf_path: Path | None = None) -> None:
        core_dir = Path(__file__).resolve().parent
        self.specs_path = specs_path or (core_dir / "aquila_specs.yaml")
        self.mjcf_path = mjcf_path or (core_dir / "aquila_mujoco.xml")

        with open(self.specs_path, "r", encoding="utf-8") as f:
            self.specs: dict[str, Any] = yaml.safe_load(f)

        self.model = mujoco.MjModel.from_xml_path(str(self.mjcf_path))
        # Load exact 257x257 alpine valley heightfield matching EnvironmentModel & Stage 3 terrain 1:1
        hfield_data = EnvironmentModel.build_hfield_matrix(half_extent_m=550.0, n_grid=257, z_max_m=45.0)
        self.model.hfield_data[:] = hfield_data
        self.data = mujoco.MjData(self.model)
        self.dt = float(self.model.opt.timestep)

        # Body IDs
        self.body_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "aquila_body")
        self.wing_l_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "left_wing")
        self.wing_r_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "right_wing")
        self.tail_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "tail_gimbal")
        self.bat_id = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "cg_battery_pack")

        # Joint IDs & qpos/dof addresses
        self.j_crank_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "crank_L")
        self.j_crank_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "crank_R")
        self.j_flap_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "flap_L")
        self.j_flap_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "flap_R")
        self.j_coupler_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "coupler_hinge_L")
        self.j_coupler_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "coupler_hinge_R")
        self.j_rotor_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "motor_rotor_L")
        self.j_rotor_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "motor_rotor_R")
        self.j_gear_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "gear_L")
        self.j_gear_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "gear_R")
        self.j_cg_slide = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "cg_slide")
        self.j_head_y = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "head_yaw")
        self.j_head_p = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "head_pitch")
        self.j_tail_p = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "tail_pitch")
        self.j_tail_y = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "tail_yaw")

        self.powertrain = DualPowertrain(self.specs)
        self.aero = UnsteadyOrnithopterAero(self.specs)
        self.env = EnvironmentModel()
        self.controller = FlightController()

        self.glide_dihedral_rad = math.radians(float(self.specs["wing"]["glide_lock_dihedral_deg"]))
        self.gear_state = 1.0
        self.last_aero: AeroOutput | None = None
        self.last_targets: ActuatorTargets | None = None
        self.reset_runway()

    def _qpos(self, jid: int) -> float:
        return float(self.data.qpos[self.model.jnt_qposadr[jid]])

    def _qvel(self, jid: int) -> float:
        return float(self.data.qvel[self.model.jnt_dofadr[jid]])

    def _set_jnt_vel(self, jid: int, val: float) -> None:
        self.data.qvel[self.model.jnt_dofadr[jid]] = val

    def _set_jnt_pos(self, jid: int, val: float) -> None:
        self.data.qpos[self.model.jnt_qposadr[jid]] = val

    def set_battery_pack(self, capacity_mah: int) -> None:
        key = "pack_2200mah" if capacity_mah >= 2000 else "pack_1300mah"
        self.powertrain.select_battery(key)
        bat_mass = float(self.specs["powertrain"]["batteries"][key]["mass_kg"])
        self.model.body_mass[self.bat_id] = bat_mass

    def reset_runway(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[0:3] = [0.0, 0.0, 0.168]
        self.data.qpos[3:7] = euler_zyx_to_quat(0.0, 0.0, 0.0)
        self.data.qvel[:] = 0.0
        self.powertrain.reset()
        self.controller.reset()
        self.gear_state = 1.0
        self._set_jnt_pos(self.j_gear_l, 0.0)
        self._set_jnt_pos(self.j_gear_r, 0.0)
        mujoco.mj_forward(self.model, self.data)

    def reset_airborne(
        self,
        pos_enu: tuple[float, float, float] = (0.0, 0.0, 28.0),
        airspeed_m_s: float = 8.5,
        pitch_deg: float = 2.0,
        yaw_deg: float = 0.0,
        throttle: float = 0.58,
    ) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.data.qpos[0:3] = list(pos_enu)
        yaw = math.radians(yaw_deg)
        pitch = math.radians(pitch_deg)
        self.data.qpos[3:7] = euler_zyx_to_quat(0.0, pitch, yaw)
        self.data.qvel[0] = airspeed_m_s * math.cos(yaw) * math.cos(pitch)
        self.data.qvel[1] = airspeed_m_s * math.sin(yaw) * math.cos(pitch)
        self.data.qvel[2] = airspeed_m_s * math.sin(pitch)
        self.data.qvel[3:6] = 0.0
        self.powertrain.reset()
        self.controller.reset()
        self.gear_state = 0.0
        self._set_jnt_pos(self.j_gear_l, -1.25)
        self._set_jnt_pos(self.j_gear_r, -1.25)
        self.data.ctrl[6] = -1.25
        self.data.ctrl[7] = -1.25

        # Match initial cruise crank & rotor spin cleanly with 24:1 ratio
        omega_crank = 2.0 * math.pi * 3.2 * (throttle / 0.58 if throttle > 0.1 else 0.0)
        self._set_jnt_vel(self.j_crank_l, omega_crank)
        self._set_jnt_vel(self.j_crank_r, omega_crank)
        self._set_jnt_vel(self.j_rotor_l, 24.0 * omega_crank)
        self._set_jnt_vel(self.j_rotor_r, 24.0 * omega_crank)
        mujoco.mj_forward(self.model, self.data)

    @staticmethod
    def _apply_body_wrench(
        xfrc: np.ndarray,
        body_id: int,
        data: mujoco.MjData,
        r_wb: np.ndarray,
        f_body: np.ndarray,
        m_about_anchor_body: np.ndarray,
        anchor_world: np.ndarray,
    ) -> None:
        """Apply body force+moment acting at `anchor_world` cleanly onto MuJoCo's CoM `xipos[body_id]`."""
        f_world = r_wb @ f_body
        m_anchor_w = r_wb @ m_about_anchor_body
        r_anchor_from_com = anchor_world - data.xipos[body_id]
        m_com_w = m_anchor_w + np.cross(r_anchor_from_com, f_world)
        xfrc[body_id, :3] = f_world
        xfrc[body_id, 3:] = m_com_w

    def step(self, cmd: PilotCommand) -> SimStateSnapshot:
        """Advance simulation by one 2 ms (500 Hz) closed-loop MuJoCo + aero + powertrain step."""
        pos_enu = self.data.qpos[0:3].copy()
        quat = self.data.qpos[3:7].copy()
        vel_enu = self.data.qvel[0:3].copy()
        omega_body = self.data.qvel[3:6].copy()

        r_wb = self.data.xmat[self.body_id].reshape(3, 3)
        roll, pitch_up, yaw = quat_to_euler_zyx(quat)

        terrain_z = self.env.terrain_height_m(float(pos_enu[0]), float(pos_enu[1]))
        agl = max(0.0, float(pos_enu[2]) - terrain_z - 0.06)

        wind_enu = self.env.wind_velocity_enu(pos_enu)
        vel_air_enu = vel_enu - wind_enu
        vel_air_body = r_wb.T @ vel_air_enu
        airspeed = float(np.linalg.norm(vel_air_enu))
        self.env.step_turbulence(airspeed, self.dt)

        q_up = -float(omega_body[1])
        mean_aoa = self.last_aero.mean_aoa_deg if self.last_aero else 0.0

        targets = self.controller.update(
            cmd=cmd,
            roll_rad=roll,
            pitch_rad=pitch_up,
            p_rate=float(omega_body[0]),
            q_rate=q_up,
            r_rate=float(omega_body[2]),
            airspeed_m_s=airspeed,
            altitude_agl_m=agl,
            climb_rate_m_s=float(vel_enu[2]),
            mean_aoa_deg=mean_aoa,
            ambient_updraft_m_s=float(wind_enu[2]),
            dt=self.dt,
        )

        # Smooth landing gear target angle (-1.25 rad tucked <-> 0.0 rad extended)
        gear_rate = self.dt / 0.55
        if self.gear_state < targets.gear_target:
            self.gear_state = min(targets.gear_target, self.gear_state + gear_rate)
        elif self.gear_state > targets.gear_target:
            self.gear_state = max(targets.gear_target, self.gear_state - gear_rate)

        # Read real crank angles & velocities FROM MuJoCo closed-loop 4-bar!
        c_pos_l = self._qpos(self.j_crank_l)
        c_vel_l = self._qvel(self.j_crank_l)
        c_pos_r = self._qpos(self.j_crank_r)
        c_vel_r = self._qvel(self.j_crank_r)

        tau_m_l, tau_m_r = self.powertrain.compute_mujoco_motor_torques(
            throttle_l=targets.throttle_l,
            throttle_r=targets.throttle_r,
            phase_offset_rad=targets.phase_offset_rad,
            glide_lock=targets.glide_lock,
            crank_pos_l_mj=c_pos_l,
            crank_vel_l_mj=c_vel_l,
            crank_pos_r_mj=c_pos_r,
            crank_vel_r_mj=c_vel_r,
            dt=self.dt,
        )

        # Apply REAL motor shaft torques + articulated gimbal/gear/CG-slide servos to MuJoCo
        self.data.ctrl[0] = tau_m_l
        self.data.ctrl[1] = tau_m_r
        self.data.ctrl[2] = -targets.tail_pitch_rad
        self.data.ctrl[3] = -targets.tail_yaw_rad
        self.data.ctrl[4] = -targets.head_yaw_rad
        self.data.ctrl[5] = -targets.head_pitch_rad
        gear_rad = -1.25 * (1.0 - self.gear_state)
        self.data.ctrl[6] = gear_rad
        self.data.ctrl[7] = gear_rad
        self.data.ctrl[8] = targets.cg_slide_m

        # Read real wing flap angles & rates FROM MuJoCo wing hinges!
        flap_l_mj = self._qpos(self.j_flap_l)
        flap_r_mj = self._qpos(self.j_flap_r)
        flap_dot_l = self._qvel(self.j_flap_l)
        flap_dot_r = self._qvel(self.j_flap_r)

        # Note: aerodynamics.py assumes flap=0 is horizontal (+dihedral_bias added inside compute).
        # Since MuJoCo wing starts at +3.5 deg dihedral (already includes 2.5+1 deg glide bias),
        # pass relative wing angle +0.01745 rad offset so dihedral alignment stays calibrated!
        flap_l_aero = flap_l_mj + math.radians(1.0)
        flap_r_aero = flap_r_mj + math.radians(1.0)
        flap_freq = 0.5 * (self.powertrain.left.flap_freq_hz + self.powertrain.right.flap_freq_hz)

        aero_out = self.aero.compute(
            vel_air_body=vel_air_body,
            omega_body=omega_body,
            flap_l=flap_l_aero,
            flap_dot_l=flap_dot_l,
            flap_ddot_l=0.0,  # Virtual air mass included in wing diaginertia for unconditional stability
            flap_r=flap_r_aero,
            flap_dot_r=flap_dot_r,
            flap_ddot_r=0.0,
            flap_freq_hz=flap_freq,
            fold_frac=targets.wing_fold,
            twist_bias_rad=targets.twist_bias_rad,
            feather_splay=targets.feather_splay,
            alula_deploy=targets.alula_deploy,
            tail_pitch_rad=targets.tail_pitch_rad,
            tail_yaw_rad=targets.tail_yaw_rad,
            tail_spread=targets.tail_spread,
            cg_slide_m=0.0,  # Physical <slide> joint cg_battery_pack already shifts real MuJoCo CoM!
            altitude_agl_m=agl,
            rho=self.env.air_density_isa(float(pos_enu[2])),
            roll_twist_rad=targets.roll_twist_rad,
        )

        # Apply aerodynamic forces directly onto left_wing, right_wing, tail_gimbal & aquila_body!
        self.data.xfrc_applied[:] = 0.0
        assert aero_out.force_wing_l_body_n is not None and aero_out.torque_wing_l_hinge_nm is not None
        assert aero_out.force_wing_r_body_n is not None and aero_out.torque_wing_r_hinge_nm is not None
        assert aero_out.force_tail_body_n is not None and aero_out.torque_tail_pivot_nm is not None
        assert aero_out.force_fuse_body_n is not None

        self._apply_body_wrench(
            self.data.xfrc_applied, self.wing_l_id, self.data, r_wb,
            aero_out.force_wing_l_body_n, aero_out.torque_wing_l_hinge_nm, self.data.xpos[self.wing_l_id],
        )
        self._apply_body_wrench(
            self.data.xfrc_applied, self.wing_r_id, self.data, r_wb,
            aero_out.force_wing_r_body_n, aero_out.torque_wing_r_hinge_nm, self.data.xpos[self.wing_r_id],
        )
        self._apply_body_wrench(
            self.data.xfrc_applied, self.tail_id, self.data, r_wb,
            aero_out.force_tail_body_n, aero_out.torque_tail_pivot_nm, self.data.xpos[self.tail_id],
        )
        self.data.xfrc_applied[self.body_id, :3] = r_wb @ aero_out.force_fuse_body_n

        mujoco.mj_step(self.model, self.data)

        aero_out.strip_forces_world = aero_out.strip_forces_world @ r_wb.T
        self.last_aero = aero_out
        self.last_targets = targets

        pos_new = self.data.qpos[0:3].copy()
        quat_new = self.data.qpos[3:7].copy()
        vel_new = self.data.qvel[0:3].copy()
        omega_new = self.data.qvel[3:6].copy()
        roll_n, pitch_n, yaw_n = quat_to_euler_zyx(quat_new)
        agl_n = max(0.0, float(pos_new[2]) - self.env.terrain_height_m(float(pos_new[0]), float(pos_new[1])) - 0.06)

        return SimStateSnapshot(
            sim_time_s=float(self.data.time),
            pos_enu_m=pos_new,
            quat_wxyz=quat_new,
            vel_enu_m_s=vel_new,
            body_rates_rad_s=omega_new,
            roll_deg=math.degrees(roll_n),
            pitch_deg=math.degrees(pitch_n),
            yaw_deg=math.degrees(yaw_n),
            airspeed_m_s=float(np.linalg.norm(vel_new - wind_enu)),
            altitude_agl_m=agl_n,
            climb_rate_m_s=float(vel_new[2]),
            crank_l_rad=self.powertrain.left.crank_angle_rad,
            crank_r_rad=self.powertrain.right.crank_angle_rad,
            flap_l_rad=self._qpos(self.j_flap_l) + self.glide_dihedral_rad,
            flap_r_rad=self._qpos(self.j_flap_r) + self.glide_dihedral_rad,
            coupler_l_rad=self._qpos(self.j_coupler_l),
            coupler_r_rad=self._qpos(self.j_coupler_r),
            motor_rpm_l=self.powertrain.left.motor_rpm,
            motor_rpm_r=self.powertrain.right.motor_rpm,
            flap_freq_hz=flap_freq,
            current_l_a=self.powertrain.left.current_a,
            current_r_a=self.powertrain.right.current_a,
            bus_voltage_v=self.powertrain.battery.bus_voltage_v,
            battery_soc=self.powertrain.battery.soc,
            elec_power_w=self.powertrain.left.elec_power_w + self.powertrain.right.elec_power_w + self.powertrain.hotel_w,
            mech_power_w=self.powertrain.left.mech_power_w + self.powertrain.right.mech_power_w,
            lift_n=aero_out.lift_n,
            thrust_n=aero_out.thrust_n,
            drag_n=aero_out.drag_n,
            cl_effective=aero_out.cl_effective,
            cd_effective=aero_out.cd_effective,
            strouhal=aero_out.strouhal,
            mean_aoa_deg=aero_out.mean_aoa_deg,
            wing_fold=targets.wing_fold,
            twist_bias_rad=targets.twist_bias_rad,
            feather_splay=targets.feather_splay,
            alula_deploy=targets.alula_deploy,
            tail_pitch_rad=targets.tail_pitch_rad,
            tail_yaw_rad=targets.tail_yaw_rad,
            tail_spread=targets.tail_spread,
            gear_deploy=1.0 + (self._qpos(self.j_gear_l) / 1.25),
            head_pitch_rad=-self._qpos(self.j_head_p),
            head_yaw_rad=-self._qpos(self.j_head_y),
            cg_slide_m=self._qpos(self.j_cg_slide),
            updraft_m_s=float(wind_enu[2]),
            aero=aero_out,
        )
