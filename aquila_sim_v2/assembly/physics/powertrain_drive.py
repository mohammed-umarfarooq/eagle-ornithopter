"""
Milestone 1 Drivetrain & Closed-Loop 4-Bar Physics Coupling at 2000 Hz.
Applies authentic dual Sunnysky X2830-1000KV motor electromechanical torques,
gearbox mesh loss, and aerodynamic spar damping directly to MuJoCo `qfrc_applied`,
leaving MuJoCo UI actuators strictly as interactive user control sliders.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco

from ..step01_motor.motor_model import MotorTelemetry, SunnyskyX2830Motor, load_assembly_specs


@dataclass
class DrivetrainTelemetry:
    motor_l: MotorTelemetry
    motor_r: MotorTelemetry
    flap_hz_l: float
    flap_hz_r: float
    stroke_deg_l: float
    stroke_deg_r: float
    crank_deg_l: float
    crank_deg_r: float
    pin_err_mm_l: float
    pin_err_mm_r: float


class DrivetrainSimulator:
    """Runs the dual 24:1 involute-geared 4-bar flapping assembly inside MuJoCo."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parents[1]
        self.mjcf_path = mjcf_path or (here / "mjcf" / "drivetrain_bench.xml")
        self.specs = load_assembly_specs()
        self.model = mujoco.MjModel.from_xml_path(str(self.mjcf_path))
        self.data = mujoco.MjData(self.model)
        self.dt = float(self.model.opt.timestep)

        def _jids(name: str) -> tuple[int, int]:
            jid = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, name)
            return int(self.model.jnt_qposadr[jid]), int(self.model.jnt_dofadr[jid])

        self.q_mot_l, self.d_mot_l = _jids("motor_l_joint")
        self.q_mot_r, self.d_mot_r = _jids("motor_r_joint")
        self.q_lay_l, self.d_lay_l = _jids("layshaft_l_joint")
        self.q_lay_r, self.d_lay_r = _jids("layshaft_r_joint")
        self.q_crk_l, self.d_crk_l = _jids("crank_l_joint")
        self.q_crk_r, self.d_crk_r = _jids("crank_r_joint")
        self.q_rck_l, self.d_rck_l = _jids("rocker_l_joint")
        self.q_rck_r, self.d_rck_r = _jids("rocker_r_joint")

        self.id_con_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_l")
        self.id_con_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_r")
        self.id_rck_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_l")
        self.id_rck_r = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_r")

        self.eta_gb = float(self.specs["gearbox_24_to_1"]["gearbox_efficiency"])
        self.motor_l = SunnyskyX2830Motor(self.specs)
        self.motor_r = SunnyskyX2830Motor(self.specs)
        self.reset()

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.motor_l.reset()
        self.motor_r.reset()
        # Default UI slider positions: SlowMo = 1.0x real-time
        self.data.ctrl[0] = 0.0   # Throttle
        self.data.ctrl[1] = 0.0   # Roll_Diff
        self.data.ctrl[2] = 0.0   # Wing_Load_Nm
        self.data.ctrl[3] = 1.0   # SlowMo
        mujoco.mj_forward(self.model, self.data)

    def _pin_b_error_m(self, body_con: int, body_rck: int, y_sign: float) -> float:
        p_con = self.data.xpos[body_con] + self.data.xmat[body_con].reshape(3, 3) @ [0.0, 0.0, 0.065000]
        p_rck = self.data.xpos[body_rck] + self.data.xmat[body_rck].reshape(3, 3) @ [0.0, -y_sign * 0.039916, -0.020779]
        diff = p_con - p_rck
        return float(math.sqrt(float(diff @ diff)))

    def step(
        self,
        throttle: float | None = None,
        roll_diff: float | None = None,
        wing_load_nm: float | None = None,
    ) -> DrivetrainTelemetry:
        thr = float(self.data.ctrl[0]) if throttle is None else float(throttle)
        rdiff = float(self.data.ctrl[1]) if roll_diff is None else float(roll_diff)
        load_nm = max(0.0, float(self.data.ctrl[2]) if wing_load_nm is None else float(wing_load_nm))

        # Electronic L/R phase-lock trim (mirrors AS5048A encoder PLL) when symmetric roll requested
        crk_l = float(self.data.qpos[self.q_crk_l])
        crk_r = float(self.data.qpos[self.q_crk_r])
        pll_trim = 0.0
        if abs(rdiff) < 0.015 and thr >= 0.05:
            err = math.atan2(math.sin(crk_l - crk_r), math.cos(crk_l - crk_r))
            pll_trim = max(-0.08, min(0.08, 0.12 * err))

        thr_l = max(0.0, min(1.0, thr - rdiff - pll_trim))
        thr_r = max(0.0, min(1.0, thr + rdiff + pll_trim))

        wm_l = float(self.data.qvel[self.d_mot_l])
        wm_r = float(self.data.qvel[self.d_mot_r])
        wr_l = float(self.data.qvel[self.d_rck_l])
        wr_r = float(self.data.qvel[self.d_rck_r])

        # Quadratic air resistance on moving wing spar stub + user controllable aero brake load
        aero_tau_l = -load_nm * math.tanh(wr_l / 2.5) - 0.0022 * wr_l * abs(wr_l)
        aero_tau_r = -load_nm * math.tanh(wr_r / 2.5) - 0.0022 * wr_r * abs(wr_r)

        # Dual motors share one 3S pack (combine bus draw estimate for realistic pack voltage sag)
        v_oc = self.motor_l.v_oc
        r_int = self.motor_l.r_int
        i_bus_prev = self.motor_l.last.bus_current_a + self.motor_r.last.bus_current_a
        v_pack = max(8.5, v_oc - i_bus_prev * r_int)

        tel_l = self.motor_l.step(thr_l, wm_l, external_load_nm=abs(aero_tau_l) / 24.0, dt=self.dt, v_oc_override=v_pack)
        tel_r = self.motor_r.step(thr_r, wm_r, external_load_nm=abs(aero_tau_r) / 24.0, dt=self.dt, v_oc_override=v_pack)

        # Gearbox viscous tooth-mesh drag (~90.2% efficiency scaled smoothly)
        gb_drag_l = -((1.0 - self.eta_gb) * max(0.0, abs(tel_l.torque_net_nm)) + 2.5e-6 * wm_l) * math.tanh(wm_l / 15.0)
        gb_drag_r = -((1.0 - self.eta_gb) * max(0.0, abs(tel_r.torque_net_nm)) + 2.5e-6 * wm_r) * math.tanh(wm_r / 15.0)

        self.data.qfrc_applied[:] = 0.0
        self.data.qfrc_applied[self.d_mot_l] = tel_l.torque_net_nm + gb_drag_l
        self.data.qfrc_applied[self.d_mot_r] = tel_r.torque_net_nm + gb_drag_r
        self.data.qfrc_applied[self.d_rck_l] = aero_tau_l
        self.data.qfrc_applied[self.d_rck_r] = aero_tau_r

        mujoco.mj_step(self.model, self.data)

        #Wing spar starts at +27.5 deg TDC at q_rck=0; negative rocker rotation sweeps downstroke -> -27.5 deg BDC
        ang_l = 27.5 + math.degrees(float(self.data.qpos[self.q_rck_l]))
        ang_r = 27.5 + math.degrees(float(self.data.qpos[self.q_rck_r]))
        wc_l = float(self.data.qvel[self.d_crk_l])
        wc_r = float(self.data.qvel[self.d_crk_r])

        return DrivetrainTelemetry(
            motor_l=tel_l,
            motor_r=tel_r,
            flap_hz_l=wc_l / (2.0 * math.pi),
            flap_hz_r=wc_r / (2.0 * math.pi),
            stroke_deg_l=ang_l,
            stroke_deg_r=ang_r,
            crank_deg_l=math.degrees(float(self.data.qpos[self.q_crk_l])) % 360.0,
            crank_deg_r=math.degrees(float(self.data.qpos[self.q_crk_r])) % 360.0,
            pin_err_mm_l=self._pin_b_error_m(self.id_con_l, self.id_rck_l, +1.0) * 1e3,
            pin_err_mm_r=self._pin_b_error_m(self.id_con_r, self.id_rck_r, -1.0) * 1e3,
        )
