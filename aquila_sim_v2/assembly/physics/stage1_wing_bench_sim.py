"""
Stage 1 Physics Simulator: Multi-Piece Foldable Feathered Wings on Dual 24:1 X2830 Bench.
Drives dual Sunnysky X2830 motors with real BLHeli RPM governor + gearbox/aero drag while
computing live geometric folded span, elbow/wrist Z-fold angles, P6-P10 & S1-S4 feather fan
tracking, and closed-loop 4-bar pin errors directly from MuJoCo body/site transforms.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import mujoco

from ..cad.build_stage1_wing_bench import (
    EL_FOLD_MAX_RAD,
    PRIMARY_SPECS,
    SECONDARY_SPECS,
    SH_SWEEP_MAX_RAD,
    TERTIAL_SPECS,
    WR_FOLD_MAX_RAD,
)
from ..step01_motor.motor_model import MotorTelemetry, SunnyskyX2830Motor, load_assembly_specs


@dataclass
class Stage1WingTelemetry:
    motor_l: MotorTelemetry
    motor_r: MotorTelemetry
    flap_hz: float
    stroke_deg_l: float
    stroke_deg_r: float
    fold_pct: float
    wingspan_m: float
    shoulder_sweep_deg: float
    elbow_fold_deg: float
    wrist_fold_deg: float
    p10_fan_deg: float
    s4_fan_deg: float
    twist_deg: float
    alula_deg: float
    pin_err_mm: float


class Stage1WingBenchSim:
    """Runs the standalone Stage 1 foldable feathered wing bench at 2000 Hz in MuJoCo."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parents[1]
        self.mjcf_path = mjcf_path or (here / "mjcf" / "stage1_folding_wings_bench.xml")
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
        self.q_sh_l, _ = _jids("shoulder_sweep_l_joint")
        self.q_el_l, _ = _jids("elbow_fold_l_joint")
        self.q_wr_l, _ = _jids("wrist_fold_l_joint")
        self.q_p10_l, _ = _jids("p10_l_joint")
        self.q_s5_l, _ = _jids("s5_l_joint")
        self.q_tw_l, _ = _jids("twist_l_joint")
        self.q_al_l, _ = _jids("alula_l_joint")

        self.id_con_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_l")
        self.id_rck_l = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_BODY, "rocker_l")

        # Pre-collect all wing-extremity sites for true geometric outer span measurement at every fold %
        span_site_names = ["site_elbow_l", "site_wrist_l", "site_elbow_r", "site_wrist_r"]
        for fname, *_ in TERTIAL_SPECS + SECONDARY_SPECS + PRIMARY_SPECS:
            span_site_names.append(f"site_{fname}_tip_l")
            span_site_names.append(f"site_{fname}_tip_r")
        self.span_site_ids = [
            mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_SITE, sname)
            for sname in span_site_names
        ]

        self.eta_gb = float(self.specs["gearbox_24_to_1"]["gearbox_efficiency"])
        self.motor_l = SunnyskyX2830Motor(self.specs)
        self.motor_r = SunnyskyX2830Motor(self.specs)
        self._last_tel: Stage1WingTelemetry | None = None
        self.reset()

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.motor_l.reset()
        self.motor_r.reset()
        # Start in level soaring-glide closed-loop crank pose (+4.66 deg gentle dihedral, 0.01 mm pin error)
        level_5 = (39.590621, -7.917860, 1.649155, -1.243491, -0.398549)
        self.data.qpos[self.q_mot_l:self.q_rck_l + 1] = level_5
        self.data.qpos[self.q_mot_r:self.q_rck_r + 1] = level_5
        self._glide_hold_mot_l = level_5[0]
        self._glide_hold_mot_r = level_5[0]
        self._was_flapping = False
        self.data.ctrl[:] = 0.0
        self.data.ctrl[1] = 1.0  # SlowMo 1.0x real-time
        mujoco.mj_forward(self.model, self.data)
        self._last_tel = self._build_telemetry(
            self.motor_l.last,
            self.motor_r.last,
        )

    def _pin_b_err_mm(self) -> float:
        p_con = self.data.xpos[self.id_con_l] + self.data.xmat[self.id_con_l].reshape(3, 3) @ [0.0, 0.0, 0.065000]
        p_rck = self.data.xpos[self.id_rck_l] + self.data.xmat[self.id_rck_l].reshape(3, 3) @ [0.0, -0.039916, -0.020779]
        diff = p_con - p_rck
        return float(math.sqrt(float(diff @ diff))) * 1e3

    def _geometric_span_m(self) -> float:
        ys = [float(self.data.site_xpos[sid][1]) for sid in self.span_site_ids]
        return max(ys) - min(ys)

    def _build_telemetry(self, tel_l: MotorTelemetry, tel_r: MotorTelemetry) -> Stage1WingTelemetry:
        sh_rad = float(self.data.qpos[self.q_sh_l])
        fold_ratio = max(0.0, min(1.0, sh_rad / SH_SWEEP_MAX_RAD))
        el_deg = math.degrees(float(self.data.qpos[self.q_el_l]))
        wr_deg = math.degrees(float(self.data.qpos[self.q_wr_l]))
        # Effective net primary P10 & secondary S5 angles in wing-planform coordinates
        p10_open_deg = PRIMARY_SPECS[-1][6]
        s5_open_deg = SECONDARY_SPECS[-1][6]
        p10_deg = p10_open_deg + math.degrees(float(self.data.qpos[self.q_p10_l]))
        s5_deg = s5_open_deg + math.degrees(float(self.data.qpos[self.q_s5_l]))

        wc_l = float(self.data.qvel[self.d_crk_l])
        return Stage1WingTelemetry(
            motor_l=tel_l,
            motor_r=tel_r,
            flap_hz=abs(wc_l) / (2.0 * math.pi),
            stroke_deg_l=27.5 + math.degrees(float(self.data.qpos[self.q_rck_l])),
            stroke_deg_r=27.5 + math.degrees(float(self.data.qpos[self.q_rck_r])),
            fold_pct=100.0 * fold_ratio,
            wingspan_m=self._geometric_span_m(),
            shoulder_sweep_deg=math.degrees(sh_rad),
            elbow_fold_deg=el_deg,
            wrist_fold_deg=wr_deg,
            p10_fan_deg=p10_deg,
            s4_fan_deg=s5_deg,
            twist_deg=math.degrees(float(self.data.qpos[self.q_tw_l])),
            alula_deg=math.degrees(float(self.data.qpos[self.q_al_l])),
            pin_err_mm=self._pin_b_err_mm(),
        )

    def step(
        self,
        throttle: float | None = None,
        fold_ratio: float | None = None,
        root_twist_rad: float | None = None,
        alula_rad: float | None = None,
    ) -> Stage1WingTelemetry:
        if throttle is not None:
            self.data.ctrl[0] = max(0.0, min(1.0, float(throttle)))
        if fold_ratio is not None:
            r = max(0.0, min(1.0, float(fold_ratio)))
            self.data.ctrl[3] = r * SH_SWEEP_MAX_RAD
        if root_twist_rad is not None:
            t = max(-0.22, min(0.22, float(root_twist_rad)))
            self.data.ctrl[4] = t
            self.data.ctrl[5] = t
        if alula_rad is not None:
            self.data.ctrl[6] = max(0.0, min(0.44, float(alula_rad)))

        thr = max(0.0, min(1.0, float(self.data.ctrl[0])))
        wm_l = float(self.data.qvel[self.d_mot_l])
        wm_r = float(self.data.qvel[self.d_mot_r])
        wr_l = float(self.data.qvel[self.d_rck_l])
        wr_r = float(self.data.qvel[self.d_rck_r])

        # Closed-loop RPM governor matching bird envelope (0.8..4.3 Hz) + smooth L/R phase lock
        if thr < 0.02:
            thr_l = 0.0
            thr_r = 0.0
            if self._was_flapping:
                self._glide_hold_mot_l = float(self.data.qpos[self.q_mot_l])
                self._glide_hold_mot_r = float(self.data.qpos[self.q_mot_r])
                self._was_flapping = False
            glide_brake_l = 0.008 * (self._glide_hold_mot_l - float(self.data.qpos[self.q_mot_l])) - 0.0020 * wm_l
            glide_brake_r = 0.008 * (self._glide_hold_mot_r - float(self.data.qpos[self.q_mot_r])) - 0.0020 * wm_r
        else:
            self._was_flapping = True
            glide_brake_l = 0.0
            glide_brake_r = 0.0
            crk_l = float(self.data.qpos[self.q_crk_l])
            crk_r = float(self.data.qpos[self.q_crk_r])
            err = math.atan2(math.sin(crk_l - crk_r), math.cos(crk_l - crk_r))
            pll_trim = max(-0.08, min(0.08, 0.14 * err))
            hz_cmd = 0.80 + (4.30 - 0.80) * ((thr - 0.02) / 0.98)
            omega_tgt = 24.0 * 2.0 * math.pi * hz_cmd
            v_bus_est = max(9.5, self.motor_l.last.bus_voltage_v)
            ff = (omega_tgt * self.motor_l.ke) / v_bus_est
            thr_l = max(0.02, min(1.0, ff + 0.0022 * (omega_tgt - wm_l) - pll_trim))
            thr_r = max(0.02, min(1.0, ff + 0.0022 * (omega_tgt - wm_r) + pll_trim))

        # Span-scaled aerodynamic air drag on flapping wing
        fold_frac = max(0.0, min(1.0, float(self.data.qpos[self.q_sh_l]) / SH_SWEEP_MAX_RAD))
        area_scale = 1.0 - 0.72 * fold_frac
        aero_l = -0.028 * area_scale * wr_l - 0.012 * area_scale * wr_l * abs(wr_l)
        aero_r = -0.028 * area_scale * wr_r - 0.012 * area_scale * wr_r * abs(wr_r)

        v_oc = self.motor_l.v_oc
        r_int = self.motor_l.r_int
        i_bus = self.motor_l.last.bus_current_a + self.motor_r.last.bus_current_a
        v_pack = max(8.5, v_oc - i_bus * r_int)

        tel_l = self.motor_l.step(thr_l, wm_l, external_load_nm=abs(aero_l) / 24.0, dt=self.dt, v_oc_override=v_pack)
        tel_r = self.motor_r.step(thr_r, wm_r, external_load_nm=abs(aero_r) / 24.0, dt=self.dt, v_oc_override=v_pack)

        gb_drag_l = -((1.0 - self.eta_gb) * max(0.0, abs(tel_l.torque_net_nm)) + 2.5e-6 * wm_l) * math.tanh(wm_l / 15.0)
        gb_drag_r = -((1.0 - self.eta_gb) * max(0.0, abs(tel_r.torque_net_nm)) + 2.5e-6 * wm_r) * math.tanh(wm_r / 15.0)

        self.data.qfrc_applied[:] = 0.0
        self.data.qfrc_applied[self.d_mot_l] = tel_l.torque_net_nm + gb_drag_l + glide_brake_l
        self.data.qfrc_applied[self.d_mot_r] = tel_r.torque_net_nm + gb_drag_r + glide_brake_r
        self.data.qfrc_applied[self.d_rck_l] = aero_l
        self.data.qfrc_applied[self.d_rck_r] = aero_r

        mujoco.mj_step(self.model, self.data)
        self._last_tel = self._build_telemetry(tel_l, tel_r)
        return self._last_tel
