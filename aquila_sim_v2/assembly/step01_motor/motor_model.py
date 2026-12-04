"""
Step 1 Electromechanical Physics: Sunnysky X2830-1000KV Brushless Motor + 3S LiPo Supply.
Zero shortcuts: models back-EMF, armature resistance, no-load iron/bearing loss (I0),
ESC PWM efficiency, real shaft mechanical power (P_mech = tau_net * omega), and thermal rise.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


def load_assembly_specs(specs_path: Path | None = None) -> dict[str, Any]:
    path = specs_path or (Path(__file__).resolve().parents[1] / "specs.yaml")
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


@dataclass
class MotorTelemetry:
    """Instantaneous electrical, mechanical, and thermal telemetry of one X2830-1000KV motor."""

    throttle: float = 0.0
    bus_voltage_v: float = 12.20
    cmd_voltage_v: float = 0.0
    back_emf_v: float = 0.0
    phase_current_a: float = 0.0
    bus_current_a: float = 0.0
    omega_rad_s: float = 0.0
    rpm: float = 0.0
    torque_em_nm: float = 0.0
    torque_loss_nm: float = 0.0
    torque_net_nm: float = 0.0
    torque_load_nm: float = 0.0
    elec_power_w: float = 0.0
    mech_power_w: float = 0.0
    copper_loss_w: float = 0.0
    iron_loss_w: float = 0.0
    efficiency: float = 0.0
    temp_c: float = 25.0


class SunnyskyX2830Motor:
    """First-principles electromechanical solver for a single Sunnysky X2830-1000KV BLDC outrunner."""

    def __init__(self, specs: dict[str, Any] | None = None) -> None:
        s = specs or load_assembly_specs()
        pt = s["powertrain"]
        bat = pt["battery_3s_1300mah"]

        self.kv = float(pt["kv_rpm_per_v"])
        self.ke = 60.0 / (2.0 * math.pi * self.kv)  # V / (rad/s)
        self.kt = self.ke                            # N*m / A
        self.rm = float(pt["rm_ohm"])
        self.i0 = float(pt["i0_no_load_a"])
        self.i_cont = float(pt["max_continuous_current_a"])
        self.i_burst = float(pt["max_burst_current_a"])
        self.eta_esc = float(pt["esc_efficiency"])

        self.v_oc = float(bat["start_v"])
        self.r_int = float(bat["internal_resistance_ohm"])
        self.viscous_b = 1.5e-6  # Subtle high-RPM aerodynamic windage on bell
        self.temp_c = 25.0
        self.last = MotorTelemetry(bus_voltage_v=self.v_oc)

    def reset(self) -> None:
        self.temp_c = 25.0
        self.last = MotorTelemetry(bus_voltage_v=self.v_oc)

    def step(
        self,
        throttle: float,
        omega_rad_s: float,
        external_load_nm: float = 0.0,
        dt: float = 0.0005,
        v_oc_override: float | None = None,
    ) -> MotorTelemetry:
        """
        Compute motor shaft torque to pass to MuJoCo joint actuator and update full telemetry.
        When throttle < 0.01, ESC phases open so rotor coasts cleanly via I0 bearing/iron friction.
        """
        thr = max(0.0, min(1.0, float(throttle)))
        voc = self.v_oc if v_oc_override is None else float(v_oc_override)
        back_emf = self.ke * omega_rad_s

        if thr < 0.01:
            # Coasting: ESC output disabled (no phantom battery draw or artificial brake)
            v_cmd = 0.0
            i_phase = 0.0
            i_bus = 0.0
            v_bus = voc
        else:
            # Solve 1-step bus sag self-consistently with PWM duty
            v_bus = self.last.bus_voltage_v
            v_cmd = thr * v_bus
            i_phase = max(-self.i_burst, min(self.i_burst, (v_cmd - back_emf) / self.rm))
            i_bus = max(0.0, thr * i_phase) / max(self.eta_esc, 0.5)
            v_bus = max(8.5, voc - i_bus * self.r_int)
            # Re-evaluate phase current at sagged bus voltage
            v_cmd = thr * v_bus
            i_phase = max(-self.i_burst, min(self.i_burst, (v_cmd - back_emf) / self.rm))
            i_bus = max(0.0, thr * i_phase) / max(self.eta_esc, 0.5)

        tau_em = self.kt * i_phase
        # Iron & bearing drag torque opposing rotor spin smoothly near zero RPM
        tau_loss = self.kt * self.i0 * math.tanh(omega_rad_s / 25.0) + self.viscous_b * omega_rad_s
        tau_net = tau_em - tau_loss

        elec_power_w = v_bus * i_bus
        mech_power_w = max(0.0, tau_net * omega_rad_s)
        copper_loss_w = (i_phase * i_phase) * self.rm
        iron_loss_w = abs(tau_loss * omega_rad_s)
        eff = (mech_power_w / elec_power_w) if elec_power_w > 0.2 else 0.0

        # Simple thermal RC model (C_th ~ 38 J/K, R_th ~ 1.6 K/W in moving bell air)
        p_heat = copper_loss_w + 0.5 * iron_loss_w
        dtemp = (p_heat - (self.temp_c - 25.0) / 1.6) * (dt / 38.0)
        self.temp_c = max(25.0, min(140.0, self.temp_c + dtemp))

        self.last = MotorTelemetry(
            throttle=thr,
            bus_voltage_v=v_bus,
            cmd_voltage_v=v_cmd,
            back_emf_v=back_emf,
            phase_current_a=i_phase,
            bus_current_a=i_bus,
            omega_rad_s=omega_rad_s,
            rpm=omega_rad_s * 60.0 / (2.0 * math.pi),
            torque_em_nm=tau_em,
            torque_loss_nm=tau_loss,
            torque_net_nm=tau_net,
            torque_load_nm=external_load_nm,
            elec_power_w=elec_power_w,
            mech_power_w=mech_power_w,
            copper_loss_w=copper_loss_w,
            iron_loss_w=iron_loss_w,
            efficiency=min(1.0, max(0.0, eff)),
            temp_c=self.temp_c,
        )
        return self.last
