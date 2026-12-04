"""Electromechanical powertrain: 3S LiPo sag, dual Sunnysky 2830-1000KV BLDCs, 24:1 gearboxes & 4-bar linkage."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

from .kinematics import FourBarLinkage, FourBarSolution


@dataclass
class MotorChannelState:
    """State of one wing drivetrain channel (Left or Right)."""

    crank_angle_rad: float = math.pi
    crank_vel_rad_s: float = 0.0
    crank_acc_rad_s2: float = 0.0
    motor_rpm: float = 0.0
    current_a: float = 0.0
    voltage_cmd_v: float = 0.0
    elec_power_w: float = 0.0
    mech_power_w: float = 0.0
    flap_freq_hz: float = 0.0
    four_bar: FourBarSolution | None = None


class BatteryModel:
    """3S LiPo discharge curve, internal resistance voltage sag, and SoC tracker."""

    def __init__(self, cfg: Mapping[str, float]) -> None:
        self.capacity_ah = float(cfg["capacity_ah"])
        self.nominal_v = float(cfg["nominal_v"])
        self.full_v = float(cfg["full_v"])
        self.empty_v = float(cfg["empty_v"])
        self.r_int = float(cfg["internal_resistance_ohm"])
        self.mass_kg = float(cfg["mass_kg"])
        self.soc = 0.92  # Start near charged 12.2V flight state
        self.bus_voltage_v = self._open_circuit_v()
        self.total_current_a = 0.0
        self.mah_used = 0.0

    def _open_circuit_v(self) -> float:
        s = max(0.0, min(1.0, self.soc))
        # Smooth nonlinear LiPo OCV curve
        return self.empty_v + (self.full_v - self.empty_v) * (0.18 * s + 0.82 * math.sqrt(s))

    def step(self, total_current_a: float, dt: float) -> float:
        self.total_current_a = max(0.0, total_current_a)
        d_ah = (self.total_current_a * dt) / 3600.0
        self.mah_used += d_ah * 1000.0
        self.soc = max(0.0, self.soc - d_ah / max(self.capacity_ah, 1e-6))
        voc = self._open_circuit_v()
        self.bus_voltage_v = max(8.5, voc - self.total_current_a * self.r_int)
        return self.bus_voltage_v


class DualPowertrain:
    """
    Coupled Left & Right BLDC + 24:1 gearbox + Grashof 4-bar crank-rocker powertrain.
    Models back-EMF, armature resistance, reflected aero + wing inertial load, and glide-lock hold.
    """

    def __init__(self, specs: Mapping[str, object], battery_key: str = "pack_1300mah") -> None:
        pt = specs["powertrain"]  # type: ignore[index]
        k4 = specs["kinematics_4bar"]  # type: ignore[index]
        wing = specs["wing"]  # type: ignore[index]

        self.kv = float(pt["kv_rpm_per_v"])
        self.ke = 60.0 / (2.0 * math.pi * self.kv)  # V / (rad/s)
        self.kt = self.ke                            # N*m / A
        self.rm = float(pt["rm_ohm"])
        self.i0 = float(pt["i0_no_load_a"])
        self.i_max = float(pt["max_continuous_current_a"]) * 1.4  # Burst headroom
        self.gear_ratio = float(pt["gear_ratio"])
        self.eta_gb = float(pt["gearbox_efficiency"])
        self.eta_esc = float(pt["esc_efficiency"])
        self.hotel_w = float(pt["avionics_hotel_power_w"])

        # Reflected motor + gearbox inertia + wing flapping + virtual added-mass inertia
        self.j_motor = float(pt["rotor_gear_reflected_inertia_kg_m2"])
        self.j_wing_plus_added = 0.0155  # 0.0114 kg*m^2 wing + ~0.0041 added-mass inertia
        self.j_crank_base = self.j_motor * (self.gear_ratio ** 2) + 0.0012

        self.linkage = FourBarLinkage(
            l1_m=float(k4["l1_ground_mm"]) * 1e-3,
            l2_m=float(k4["l2_crank_mm"]) * 1e-3,
            l3_m=float(k4["l3_coupler_mm"]) * 1e-3,
            l4_m=float(k4["l4_rocker_mm"]) * 1e-3,
            o2_x_m=float(k4["o2_x_mm"]) * 1e-3,
            o2_y_m=float(k4["o2_y_mm"]) * 1e-3,
        )

        self.glide_dihedral_rad = math.radians(float(wing["glide_lock_dihedral_deg"]))
        self.glide_crank_rad = self.linkage.crank_angle_for_glide_dihedral(self.glide_dihedral_rad)

        self.batteries = pt["batteries"]  # type: ignore[index]
        self.battery_key = battery_key
        self.battery = BatteryModel(self.batteries[battery_key])  # type: ignore[index]

        # Start wings in neutral glide dihedral
        self.left = MotorChannelState(crank_angle_rad=self.glide_crank_rad)
        self.right = MotorChannelState(crank_angle_rad=self.glide_crank_rad)
        self.left.four_bar = self.linkage.solve(self.left.crank_angle_rad, 0.0, 0.0)
        self.right.four_bar = self.linkage.solve(self.right.crank_angle_rad, 0.0, 0.0)

    def select_battery(self, battery_key: str) -> None:
        if battery_key in self.batteries:
            self.battery_key = battery_key
            self.battery = BatteryModel(self.batteries[battery_key])  # type: ignore[index]

    def reset(self, crank_angle_rad: float | None = None) -> None:
        angle = self.glide_crank_rad if crank_angle_rad is None else crank_angle_rad
        self.battery = BatteryModel(self.batteries[self.battery_key])  # type: ignore[index]
        self.left = MotorChannelState(crank_angle_rad=angle)
        self.right = MotorChannelState(crank_angle_rad=angle)
        self.left.four_bar = self.linkage.solve(angle, 0.0, 0.0)
        self.right.four_bar = self.linkage.solve(angle, 0.0, 0.0)

    def _step_channel(
        self,
        ch: MotorChannelState,
        throttle: float,
        glide_lock: bool,
        target_phase_offset_rad: float,
        other_crank_rad: float,
        wing_load_torque_nm: float,
        v_bus: float,
        dt: float,
    ) -> None:
        throttle = max(0.0, min(1.0, throttle))
        if glide_lock or throttle < 0.02:
            # Closed-loop regenerative/stepper crank hold at neutral glide dihedral (+3.5 deg)
            err = math.atan2(math.sin(self.glide_crank_rad - ch.crank_angle_rad), math.cos(self.glide_crank_rad - ch.crank_angle_rad))
            v_cmd = max(-0.35 * v_bus, min(0.35 * v_bus, 3.2 * err - 0.14 * ch.crank_vel_rad_s))
        else:
            # ESC duty scaling: 2830-1000KV on 3S has 140% speed reserve; 48% duty = ~3.2 Hz, 72% = ~4.4 Hz max
            duty = 0.72 * throttle
            if abs(target_phase_offset_rad) > 1e-4 or abs(other_crank_rad - ch.crank_angle_rad) > 1e-4:
                desired_err = math.atan2(
                    math.sin(other_crank_rad + target_phase_offset_rad - ch.crank_angle_rad),
                    math.cos(other_crank_rad + target_phase_offset_rad - ch.crank_angle_rad),
                )
                duty = max(0.0, min(0.85, duty + 0.03 * desired_err))
            v_cmd = duty * v_bus

        omega_m = ch.crank_vel_rad_s * self.gear_ratio
        back_emf = self.ke * omega_m
        i_motor = (v_cmd - back_emf) / self.rm
        i_motor = max(-self.i_max, min(self.i_max, i_motor))

        # Electromagnetic torque reflected to crank shaft
        tau_motor = self.kt * (i_motor - math.copysign(min(abs(i_motor), self.i0), i_motor))
        tau_crank_drive = tau_motor * self.gear_ratio * self.eta_gb

        # Mechanical damping & reflected wing circulatory aerodynamic torque (added-mass inertia is in j_eff)
        fb_prev = ch.four_bar or self.linkage.solve(ch.crank_angle_rad, ch.crank_vel_rad_s, 0.0)
        ratio_42 = (fb_prev.rocker_vel_rad_s / ch.crank_vel_rad_s) if abs(ch.crank_vel_rad_s) > 0.2 else 0.35
        ratio_42 = max(-0.8, min(0.8, ratio_42))
        j_eff = self.j_crank_base + self.j_wing_plus_added * (ratio_42 * ratio_42)
        tau_crank_load = wing_load_torque_nm * ratio_42 + 0.018 * ch.crank_vel_rad_s

        alpha_c = (tau_crank_drive - tau_crank_load) / j_eff
        alpha_c = max(-250.0, min(250.0, alpha_c))
        ch.crank_vel_rad_s = max(-2.0, min(32.0, ch.crank_vel_rad_s + alpha_c * dt))
        ch.crank_angle_rad = (ch.crank_angle_rad + ch.crank_vel_rad_s * dt) % (2.0 * math.pi)
        ch.crank_acc_rad_s2 = alpha_c

        ch.motor_rpm = abs(ch.crank_vel_rad_s * self.gear_ratio) * (60.0 / (2.0 * math.pi))
        ch.flap_freq_hz = ch.crank_vel_rad_s / (2.0 * math.pi)
        ch.current_a = abs(i_motor) * abs(v_cmd / max(v_bus, 1.0)) if not glide_lock else abs(i_motor) * 0.25
        ch.voltage_cmd_v = v_cmd
        ch.elec_power_w = (v_bus * ch.current_a) / max(self.eta_esc, 0.5)
        ch.mech_power_w = max(0.0, tau_crank_drive * ch.crank_vel_rad_s)
        ch.four_bar = self.linkage.solve(ch.crank_angle_rad, ch.crank_vel_rad_s, alpha_c)

    def step(
        self,
        throttle_l: float,
        throttle_r: float,
        phase_offset_rad: float,
        glide_lock: bool,
        wing_torque_l_nm: float,
        wing_torque_r_nm: float,
        dt: float,
    ) -> tuple[FourBarSolution, FourBarSolution]:
        v_bus = self.battery.bus_voltage_v
        prev_l = self.left.crank_angle_rad
        prev_r = self.right.crank_angle_rad

        self._step_channel(
            self.left, throttle_l, glide_lock, -0.5 * phase_offset_rad, prev_r, wing_torque_l_nm, v_bus, dt
        )
        self._step_channel(
            self.right, throttle_r, glide_lock, 0.5 * phase_offset_rad, prev_l, wing_torque_r_nm, v_bus, dt
        )

        i_hotel = self.hotel_w / max(v_bus, 1.0)
        self.battery.step(self.left.current_a + self.right.current_a + i_hotel, dt)
        assert self.left.four_bar is not None and self.right.four_bar is not None
        return self.left.four_bar, self.right.four_bar

    def compute_mujoco_motor_torques(
        self,
        throttle_l: float,
        throttle_r: float,
        phase_offset_rad: float,
        glide_lock: bool,
        crank_pos_l_mj: float,
        crank_vel_l_mj: float,
        crank_pos_r_mj: float,
        crank_vel_r_mj: float,
        dt: float,
    ) -> tuple[float, float]:
        """
        True MuJoCo hardware-in-the-loop brushless ESC + motor electromagnetic solver.
        Reads actual crank angular state (rad, rad/s) integrated by MuJoCo's closed-loop 4-bar + 24:1 gears,
        computes back-EMF -> armature current -> electromagnetic shaft torque tau_motor_nm (N*m) applied
        directly to MuJoCo's motor_rotor_L/R torque actuators!
        """
        v_bus = self.battery.bus_voltage_v
        # Note: MuJoCo crank_L/R qpos=0 starts at glide_crank_rad (t2_0)
        abs_angle_l = (self.glide_crank_rad + crank_pos_l_mj) % (2.0 * math.pi)
        abs_angle_r = (self.glide_crank_rad + crank_pos_r_mj) % (2.0 * math.pi)

        def calc_channel(
            ch: MotorChannelState,
            thr: float,
            c_abs: float,
            c_pos_mj: float,
            c_vel: float,
            other_abs: float,
            p_off: float,
        ) -> float:
            thr = max(0.0, min(1.0, thr))
            if glide_lock or thr < 0.02:
                # Stiff FOC / stepper glide-lock brake holding crank smoothly at qpos=0 (+3.5 deg dihedral)
                err = math.atan2(math.sin(-c_pos_mj), math.cos(-c_pos_mj))
                v_cmd = 0.0
                omega_m = c_vel * self.gear_ratio
                tau_hold = max(-0.28, min(0.28, 1.4 * err - 0.10 * c_vel))
                i_motor = tau_hold / max(self.kt, 1e-4)
                ch.crank_acc_rad_s2 = (c_vel - ch.crank_vel_rad_s) / max(dt, 1e-6)
                ch.crank_angle_rad = c_abs
                ch.crank_vel_rad_s = c_vel
                ch.motor_rpm = abs(omega_m) * (60.0 / (2.0 * math.pi))
                ch.flap_freq_hz = c_vel / (2.0 * math.pi)
                ch.current_a = min(1.5, abs(i_motor) * 0.15)
                ch.voltage_cmd_v = 0.0
                ch.elec_power_w = v_bus * ch.current_a
                ch.mech_power_w = 0.0
                ch.four_bar = self.linkage.solve(c_abs, c_vel, ch.crank_acc_rad_s2)
                return tau_hold
            else:
                duty = 0.72 * thr
                if abs(p_off) > 1e-4 or abs(other_abs - c_abs) > 1e-4:
                    d_err = math.atan2(math.sin(other_abs + p_off - c_abs), math.cos(other_abs + p_off - c_abs))
                    duty = max(0.0, min(0.88, duty + 0.03 * d_err))
                v_cmd = duty * v_bus

            omega_m = c_vel * self.gear_ratio
            back_emf = self.ke * omega_m
            i_motor = max(-self.i_max, min(self.i_max, (v_cmd - back_emf) / self.rm))

            # Net motor shaft torque after gearbox efficiency & no-load iron loss
            tau_m = self.kt * (i_motor - math.copysign(min(abs(i_motor), self.i0), i_motor)) * self.eta_gb
            tau_m -= (0.0008 * c_vel)  # Bearing viscous drag reflected to motor shaft

            ch.crank_acc_rad_s2 = (c_vel - ch.crank_vel_rad_s) / max(dt, 1e-6)
            ch.crank_angle_rad = c_abs
            ch.crank_vel_rad_s = c_vel
            ch.motor_rpm = abs(omega_m) * (60.0 / (2.0 * math.pi))
            ch.flap_freq_hz = c_vel / (2.0 * math.pi)
            ch.current_a = abs(i_motor) * abs(v_cmd / max(v_bus, 1.0)) if not glide_lock else abs(i_motor) * 0.25
            ch.voltage_cmd_v = v_cmd
            ch.elec_power_w = (v_bus * ch.current_a) / max(self.eta_esc, 0.5)
            ch.mech_power_w = max(0.0, tau_m * omega_m)
            ch.four_bar = self.linkage.solve(c_abs, c_vel, ch.crank_acc_rad_s2)
            return tau_m

        tau_l = calc_channel(self.left, throttle_l, abs_angle_l, crank_pos_l_mj, crank_vel_l_mj, abs_angle_r, -0.5 * phase_offset_rad)
        tau_r = calc_channel(self.right, throttle_r, abs_angle_r, crank_pos_r_mj, crank_vel_r_mj, abs_angle_l, 0.5 * phase_offset_rad)

        i_hotel = self.hotel_w / max(v_bus, 1.0)
        self.battery.step(self.left.current_a + self.right.current_a + i_hotel, dt)
        return tau_l, tau_r
