"""
Milestone 2 Full-Airframe Wind-Tunnel & Aero-Structural Simulator at 2000 Hz.
Couples dual X2830 motors + 24:1 spur gears + closed-loop 4-bar linkages + sliding 145g 3S LiPo
+ 1.50m stepped morphing wings with DeLaurier/FlapSim unsteady strip aerodynamics via mj_applyFT.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco
import numpy as np

from aquila_sim_v2.core.aerodynamics import AeroOutput, UnsteadyOrnithopterAero
from ..step01_motor.motor_model import MotorTelemetry, SunnyskyX2830Motor, load_assembly_specs


@dataclass
class WindTunnelTelemetry:
    motor_l: MotorTelemetry
    motor_r: MotorTelemetry
    aero: AeroOutput
    flap_hz: float
    stroke_deg_l: float
    stroke_deg_r: float
    heave_m: float
    pitch_deg: float
    roll_deg: float
    battery_slide_mm: float
    wrist_fold_deg: float
    twist_deg: float
    alula_deg: float
    pin_err_mm: float


class WindTunnelSimulator:
    """Runs the 0.950 kg winged + battery-rail assembly on the 3-DOF wind-tunnel gimbal."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parents[1]
        self.mjcf_path = mjcf_path or (here / "mjcf" / "aquila_m2_windtunnel.xml")
        self.specs = load_assembly_specs()
        self.model = mujoco.MjModel.from_xml_path(str(self.mjcf_path))
        self.data = mujoco.MjData(self.model)
        self.dt = float(self.model.opt.timestep)

        def _jids(name: str) -> tuple[int, int]:
            jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name)
            return int(self.model.jnt_qposadr[jid]), int(self.model.jnt_dofadr[jid])

        self.q_mot_l, self.d_mot_l = _jids("motor_l_joint")
        self.q_mot_r, self.d_mot_r = _jids("motor_r_joint")
        self.q_crk_l, self.d_crk_l = _jids("crank_l_joint")
        self.q_crk_r, self.d_crk_r = _jids("crank_r_joint")
        self.q_rck_l, self.d_rck_l = _jids("rocker_l_joint")
        self.q_rck_r, self.d_rck_r = _jids("rocker_r_joint")
        self.q_bat, self.d_bat = _jids("battery_slide_joint")
        self.q_fold_l, _ = _jids("wrist_fold_l_joint")
        self.q_twist_l, _ = _jids("twist_l_joint")
        self.q_twist_r, _ = _jids("twist_r_joint")
        self.q_alula_l, _ = _jids("alula_l_joint")
        self.q_tail_p, _ = _jids("tail_pitch_joint")
        self.q_heave, self.d_heave = _jids("rig_heave_joint")
        self.q_pitch, self.d_pitch = _jids("rig_pitch_joint")
        self.q_roll, self.d_roll = _jids("rig_roll_joint")

        self.id_airframe = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "airframe")
        self.id_rck_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_l")
        self.id_rck_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_r")
        self.id_con_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_l")

        self.eta_gb = float(self.specs["gearbox_24_to_1"]["gearbox_efficiency"])
        self.rho = float(self.specs["aerodynamics"]["rho_sea_level_kg_m3"])
        self.tail_arm = float(self.specs["empennage"]["tail_arm_m"])
        self.motor_l = SunnyskyX2830Motor(self.specs)
        self.motor_r = SunnyskyX2830Motor(self.specs)
        self.aero = UnsteadyOrnithopterAero(self.specs)
        self.reset()

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.motor_l.reset()
        self.motor_r.reset()
        self.data.ctrl[:] = 0.0
        self.data.ctrl[1] = 8.5   # Default cruise wind tunnel 8.5 m/s
        self.data.ctrl[3] = 0.75  # P6-P10 slotted primaries splay
        self.data.ctrl[4] = 1.00  # SlowMo = 1.0x real-time
        self.data.ctrl[10] = 0.05 # Balanced cruise tail elevator trim (+2.9 deg, trims pitch ~0 deg at 0mm CG)
        mujoco.mj_forward(self.model, self.data)

    @property
    def total_mass_kg(self) -> float:
        return float(np.sum(self.model.body_mass))

    def step(
        self,
        throttle: float | None = None,
        airspeed_mps: float | None = None,
        roll_diff: float | None = None,
        feather_splay: float | None = None,
        battery_cg_m: float | None = None,
        wrist_fold_rad: float | None = None,
        root_twist_l: float | None = None,
        root_twist_r: float | None = None,
        alula_rad: float | None = None,
        tail_pitch_rad: float | None = None,
    ) -> WindTunnelTelemetry:
        if throttle is not None:
            self.data.ctrl[0] = throttle
        if airspeed_mps is not None:
            self.data.ctrl[1] = airspeed_mps
        if roll_diff is not None:
            self.data.ctrl[2] = roll_diff
        if feather_splay is not None:
            self.data.ctrl[3] = feather_splay
        if battery_cg_m is not None:
            self.data.ctrl[5] = battery_cg_m
        if wrist_fold_rad is not None:
            self.data.ctrl[6] = wrist_fold_rad
        if root_twist_l is not None:
            self.data.ctrl[7] = root_twist_l
        if root_twist_r is not None:
            self.data.ctrl[8] = root_twist_r
        if alula_rad is not None:
            self.data.ctrl[9] = alula_rad
        if tail_pitch_rad is not None:
            self.data.ctrl[10] = tail_pitch_rad

        thr = max(0.0, min(1.0, float(self.data.ctrl[0])))
        v_wind = max(0.0, float(self.data.ctrl[1]))
        rdiff = float(self.data.ctrl[2])
        splay = max(0.0, min(1.0, float(self.data.ctrl[3])))

        wm_l = float(self.data.qvel[self.d_mot_l])
        wm_r = float(self.data.qvel[self.d_mot_r])
        wc_l = float(self.data.qvel[self.d_crk_l])
        flap_hz = abs(wc_l) / (2.0 * math.pi)

        # Real STM32 + BLHeli_32 closed-loop RPM governor: maps pilot Throttle 2%..100% -> 0.8..4.50 Hz!
        # Prevents wild 8.3 Hz wing overspeed at 100% while preserving voltage headroom on heavy downstrokes.
        if thr < 0.02:
            thr_l = 0.0
            thr_r = 0.0
        else:
            crk_l = float(self.data.qpos[self.q_crk_l])
            crk_r = float(self.data.qpos[self.q_crk_r])
            pll_trim = 0.0
            if abs(rdiff) < 0.015:
                err = math.atan2(math.sin(crk_l - crk_r), math.cos(crk_l - crk_r))
                pll_trim = max(-0.08, min(0.08, 0.14 * err))

            hz_cmd = 0.80 + (4.50 - 0.80) * ((thr - 0.02) / 0.98)
            hz_l = max(0.4, hz_cmd * (1.0 - 0.55 * rdiff))
            hz_r = max(0.4, hz_cmd * (1.0 + 0.55 * rdiff))
            omega_tgt_l = 24.0 * 2.0 * math.pi * hz_l
            omega_tgt_r = 24.0 * 2.0 * math.pi * hz_r
            v_bus_est = max(9.5, self.motor_l.last.bus_voltage_v)
            ff_l = (omega_tgt_l * self.motor_l.ke) / v_bus_est
            ff_r = (omega_tgt_r * self.motor_r.ke) / v_bus_est
            thr_l = max(0.02, min(1.0, ff_l + 0.0022 * (omega_tgt_l - wm_l) - pll_trim))
            thr_r = max(0.02, min(1.0, ff_r + 0.0022 * (omega_tgt_r - wm_r) + pll_trim))

        r_body = self.data.xmat[self.id_airframe].reshape(3, 3)
        # Aircraft velocity relative to wind-tunnel air flowing -X_world at speed v_wind -> body sees +v_wind along +X_world
        vel_world_air = np.array([v_wind, 0.0, float(self.data.qvel[self.d_heave])], dtype=float)
        vel_air_body = r_body.T @ vel_world_air
        omega_body = np.array([
            float(self.data.qvel[self.d_roll]),
            float(self.data.qvel[self.d_pitch]),
            0.0,
        ], dtype=float)

        flap_l = math.radians(27.5) + float(self.data.qpos[self.q_rck_l])
        flap_r = math.radians(27.5) + float(self.data.qpos[self.q_rck_r])
        fdot_l = float(self.data.qvel[self.d_rck_l])
        fdot_r = float(self.data.qvel[self.d_rck_r])
        fddot_l = float(self.data.qacc[self.d_rck_l])
        fddot_r = float(self.data.qacc[self.d_rck_r])

        fold_frac = max(0.0, float(self.data.qpos[self.q_fold_l]) / 0.48)
        tw_l = float(self.data.qpos[self.q_twist_l])
        tw_r = float(self.data.qpos[self.q_twist_r])
        alula_deploy = max(0.0, float(self.data.qpos[self.q_alula_l]) / 0.44)
        cg_slide_m = float(self.data.qpos[self.q_bat])
        heave_m = float(self.data.qpos[self.q_heave])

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
            feather_splay=splay,
            alula_deploy=alula_deploy,
            tail_pitch_rad=float(self.data.qpos[self.q_tail_p]),
            tail_yaw_rad=0.0,
            tail_spread=0.45,
            cg_slide_m=cg_slide_m,
            altitude_agl_m=max(0.25, 0.92 + heave_m),
            rho=self.rho,
            roll_twist_rad=0.5 * (tw_l - tw_r),
        )

        # Dual BLDC motor solve (reflected aero hinge torque + shared 3S pack sag)
        load_l_eff = abs(float(ao.wing_torque_l_nm)) / 24.0
        load_r_eff = abs(float(ao.wing_torque_r_nm)) / 24.0
        i_pack_prev = self.motor_l.last.bus_current_a + self.motor_r.last.bus_current_a
        v_pack = max(8.5, self.motor_l.v_oc - i_pack_prev * self.motor_l.r_int)

        tel_l = self.motor_l.step(thr_l, wm_l, external_load_nm=load_l_eff, dt=self.dt, v_oc_override=v_pack)
        tel_r = self.motor_r.step(thr_r, wm_r, external_load_nm=load_r_eff, dt=self.dt, v_oc_override=v_pack)

        gb_drag_l = -((1.0 - self.eta_gb) * abs(tel_l.torque_net_nm) + 2.5e-6 * wm_l) * math.tanh(wm_l / 15.0)
        gb_drag_r = -((1.0 - self.eta_gb) * abs(tel_r.torque_net_nm) + 2.5e-6 * wm_r) * math.tanh(wm_r / 15.0)

        self.data.qfrc_applied[:] = 0.0
        self.data.qfrc_applied[self.d_mot_l] = tel_l.torque_net_nm + gb_drag_l
        self.data.qfrc_applied[self.d_mot_r] = tel_r.torque_net_nm + gb_drag_r

        # Apply exact 3D wing aerodynamic forces & hinge torques via MuJoCo Jacobian (mj_applyFT)
        zeros3 = np.zeros(3, dtype=float)
        if ao.force_wing_l_body_n is not None and ao.torque_wing_l_hinge_nm is not None:
            f_wl = r_body @ ao.force_wing_l_body_n
            m_wl = r_body @ ao.torque_wing_l_hinge_nm
            mujoco.mj_applyFT(self.model, self.data, f_wl, m_wl, self.data.xpos[self.id_rck_l], self.id_rck_l, self.data.qfrc_applied)
        if ao.force_wing_r_body_n is not None and ao.torque_wing_r_hinge_nm is not None:
            f_wr = r_body @ ao.force_wing_r_body_n
            m_wr = r_body @ ao.torque_wing_r_hinge_nm
            mujoco.mj_applyFT(self.model, self.data, f_wr, m_wr, self.data.xpos[self.id_rck_r], self.id_rck_r, self.data.qfrc_applied)

        # Apply fuselage drag + stabilizer pitch stability moment about CoM
        com_w = self.data.xipos[self.id_airframe]
        if ao.force_fuse_body_n is not None:
            mujoco.mj_applyFT(self.model, self.data, r_body @ ao.force_fuse_body_n, zeros3, com_w, self.id_airframe, self.data.qfrc_applied)
        if ao.force_tail_body_n is not None:
            ft_w = r_body @ ao.force_tail_body_n
            mt_b = np.array([0.0, self.tail_arm * float(ao.force_tail_body_n[2]), -self.tail_arm * float(ao.force_tail_body_n[1])], dtype=float)
            mujoco.mj_applyFT(self.model, self.data, ft_w, r_body @ mt_b, com_w, self.id_airframe, self.data.qfrc_applied)

        mujoco.mj_step(self.model, self.data)

        p_con = self.data.xpos[self.id_con_l] + self.data.xmat[self.id_con_l].reshape(3, 3) @ np.array([0.0, 0.0, 0.065000])
        p_rck = self.data.xpos[self.id_rck_l] + self.data.xmat[self.id_rck_l].reshape(3, 3) @ np.array([0.0, -0.039916, -0.020779])
        pin_err_mm = float(np.linalg.norm(p_con - p_rck)) * 1e3

        # +rig_pitch_joint is rotation around +Y (nose DOWN), so nose-UP Euler pitch = -qpos[pitch]
        return WindTunnelTelemetry(
            motor_l=tel_l,
            motor_r=tel_r,
            aero=ao,
            flap_hz=flap_hz,
            stroke_deg_l=27.5 + math.degrees(float(self.data.qpos[self.q_rck_l])),
            stroke_deg_r=27.5 + math.degrees(float(self.data.qpos[self.q_rck_r])),
            heave_m=heave_m,
            pitch_deg=-math.degrees(float(self.data.qpos[self.q_pitch])),
            roll_deg=math.degrees(float(self.data.qpos[self.q_roll])),
            battery_slide_mm=cg_slide_m * 1e3,
            wrist_fold_deg=math.degrees(float(self.data.qpos[self.q_fold_l])),
            twist_deg=0.5 * math.degrees(tw_l + tw_r),
            alula_deg=math.degrees(float(self.data.qpos[self.q_alula_l])),
            pin_err_mm=pin_err_mm,
        )
