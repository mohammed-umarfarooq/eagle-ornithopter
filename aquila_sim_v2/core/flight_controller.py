"""Avionics & flight controller supporting Manual, FBW Stabilized, Thermal Auto-Soar, and Stoop/Perch."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass
class PilotCommand:
    """All 14+ controllable pilot & engineering channels."""

    throttle: float = 0.0                  # 0..1 master throttle
    throttle_l_override: float = -1.0      # -1 = coupled to master, else 0..1
    throttle_r_override: float = -1.0      # -1 = coupled to master, else 0..1
    diff_split: float = 0.0                # -1..+1 roll/yaw differential flap command
    phase_offset_deg: float = 0.0          # 0..180 deg crank phase offset
    glide_lock: bool = False               # Lock wings at +3.5 deg dihedral

    wing_fold: float = 0.0                 # 0..1 elbow/wrist fold fraction
    twist_bias_deg: float = 0.0            # -15..+15 deg active torsion bias
    feather_splay: float = 0.75            # 0..1 P6-P10 tip splay & venting
    alula_mode: str = "auto"               # "auto", "on", "off"

    tail_pitch_cmd: float = 0.0            # -1..+1 (+1 = pitch nose up)
    tail_yaw_cmd: float = 0.0              # -1..+1 (+1 = yaw right)
    tail_spread: float = 0.35              # 0..1 (280mm cruise -> 440mm flare)

    gear_deploy: bool = True               # Retractable landing gear / talons
    talon_grip: bool = False               # Perching claw close
    head_mode: str = "horizon"             # "horizon", "turn", "free"
    head_pitch_deg: float = 0.0            # Manual head pitch when free
    head_yaw_deg: float = 0.0              # Manual head yaw when free
    cg_slide_mm: float = 0.0               # -25..+25 mm battery tray CG shift

    mode: str = "FBW_STAB"                 # "MANUAL", "FBW_STAB", "AUTO_SOAR", "STOOP_PERCH"


@dataclass
class ActuatorTargets:
    """Resolved actuator commands fed to powertrain & aerodynamics."""

    throttle_l: float
    throttle_r: float
    phase_offset_rad: float
    glide_lock: bool
    wing_fold: float
    twist_bias_rad: float
    feather_splay: float
    alula_deploy: float
    tail_pitch_rad: float
    tail_yaw_rad: float
    tail_spread: float
    gear_target: float
    head_pitch_rad: float
    head_yaw_rad: float
    cg_slide_m: float
    roll_twist_rad: float = 0.0


class FlightController:
    """Computes actuator targets across Manual, FBW PID, Thermal Auto-Soar, and Stoop/Perch modes."""

    def __init__(self) -> None:
        self.tail_pitch_max = math.radians(25.0)
        self.tail_yaw_max = math.radians(20.0)
        self._pitch_int = 0.0
        self._roll_int = 0.0
        self._yaw_int = 0.0

    def reset(self) -> None:
        self._pitch_int = 0.0
        self._roll_int = 0.0
        self._yaw_int = 0.0
        self._soar_gliding = False

    def reset(self) -> None:
        self._pitch_int = 0.0
        self._roll_int = 0.0
        self._yaw_int = 0.0
        self._soar_gliding = False

    def update(
        self,
        cmd: PilotCommand,
        roll_rad: float,
        pitch_rad: float,
        p_rate: float,
        q_rate: float,
        r_rate: float,
        airspeed_m_s: float,
        altitude_agl_m: float,
        climb_rate_m_s: float,
        mean_aoa_deg: float,
        ambient_updraft_m_s: float,
        dt: float,
    ) -> ActuatorTargets:
        # Base throttle split
        base_thr = max(0.0, min(1.0, cmd.throttle))
        thr_l = base_thr if cmd.throttle_l_override < 0.0 else max(0.0, min(1.0, cmd.throttle_l_override))
        thr_r = base_thr if cmd.throttle_r_override < 0.0 else max(0.0, min(1.0, cmd.throttle_r_override))

        tail_p = cmd.tail_pitch_cmd * self.tail_pitch_max
        tail_y = cmd.tail_yaw_cmd * self.tail_yaw_max
        tail_spread = max(0.0, min(1.0, cmd.tail_spread))
        fold = max(0.0, min(1.0, cmd.wing_fold))
        glide = cmd.glide_lock
        splay = max(0.0, min(1.0, cmd.feather_splay))
        roll_twist = 0.0

        if cmd.mode == "MANUAL":
            if abs(cmd.diff_split) > 1e-3 and cmd.throttle_l_override < 0.0 and cmd.throttle_r_override < 0.0:
                thr_l = max(0.0, min(1.0, base_thr + 0.18 * cmd.diff_split))
                thr_r = max(0.0, min(1.0, base_thr - 0.18 * cmd.diff_split))
            roll_twist = math.radians(5.0) * cmd.diff_split

        elif cmd.mode == "FBW_STAB":
            # ArduPilot/PX4-style stabilized attitude control (aquila_mixer.param)
            if altitude_agl_m < 0.45 and airspeed_m_s < 2.2 and base_thr <= 0.05:
                thr_l = thr_r = 0.0
                tail_p = cmd.tail_pitch_cmd * 0.4 * self.tail_pitch_max
                tail_y = cmd.tail_yaw_cmd * 0.4 * self.tail_yaw_max
                roll_twist = 0.0
            else:
                base_pitch = -math.radians(1.5) if (glide or base_thr < 0.05) else math.radians(2.0)
                target_pitch = cmd.tail_pitch_cmd * math.radians(22.0) + base_pitch
                target_roll = cmd.diff_split * math.radians(30.0)

                err_p = target_pitch - pitch_rad
                err_r = target_roll - roll_rad
                self._pitch_int = max(-0.25, min(0.25, self._pitch_int + err_p * dt))
                self._roll_int = max(-0.25, min(0.25, self._roll_int + err_r * dt))

                elev_norm = 1.40 * err_p + 0.18 * self._pitch_int - 0.30 * q_rate
                tail_p = max(-self.tail_pitch_max, min(self.tail_pitch_max, elev_norm * self.tail_pitch_max))

                # Roll via differential flapping + differential wing-twist warping + coordinated tail yaw
                roll_out = 0.85 * err_r + 0.10 * self._roll_int - 0.25 * p_rate
                diff = max(-0.30, min(0.30, 0.45 * roll_out))
                if cmd.throttle_l_override < 0.0 and cmd.throttle_r_override < 0.0 and not glide and base_thr > 0.05:
                    thr_l = max(0.0, min(1.0, base_thr + diff))
                    thr_r = max(0.0, min(1.0, base_thr - diff))
                roll_twist = max(-math.radians(5.5), min(math.radians(5.5), 0.75 * roll_out * math.radians(5.5)))
                yaw_coord = cmd.tail_yaw_cmd * 0.8 + 0.35 * target_roll + 0.25 * r_rate
                tail_y = max(-self.tail_yaw_max, min(self.tail_yaw_max, yaw_coord * self.tail_yaw_max))

        elif cmd.mode == "AUTO_SOAR":
            # Authentic raptor flap-to-climb -> locked-wing thermal surf/glide cycle
            splay = 1.0
            tail_spread = 0.85
            if altitude_agl_m < 0.45 and airspeed_m_s < 2.2:
                # Standing idle on runway until pilot launches or advances throttle
                self._soar_gliding = False
                if base_thr <= 0.05:
                    glide = False
                    thr_l = thr_r = 0.0
                    fold = max(fold, 0.25)
                    tail_spread = 0.25
                    tail_p = 0.0
                    tail_y = 0.0
                else:
                    glide = False
                    thr_l = thr_r = max(0.72, base_thr)
                    target_pitch = math.radians(10.0)
                    target_bank = 0.0
                    elev_norm = 1.4 * (target_pitch - pitch_rad) - 0.30 * q_rate
                    tail_p = max(-self.tail_pitch_max, min(self.tail_pitch_max, elev_norm * self.tail_pitch_max))
            else:
                if ambient_updraft_m_s > 0.55 and altitude_agl_m > 12.0:
                    self._soar_gliding = True
                    glide = True
                    thr_l = thr_r = 0.0
                    fold = 0.0
                    target_bank = math.radians(24.0)
                    target_pitch = math.radians(1.5)
                else:
                    if cmd.glide_lock:
                        self._soar_gliding = True
                    elif self._soar_gliding:
                        if altitude_agl_m < 11.0 or airspeed_m_s < 6.8:
                            self._soar_gliding = False
                    else:
                        if altitude_agl_m >= 22.0 and airspeed_m_s >= 8.2:
                            self._soar_gliding = True

                    if self._soar_gliding and not (cmd.throttle > 0.78):
                        glide = True
                        thr_l = thr_r = 0.0
                        target_bank = cmd.diff_split * math.radians(28.0)
                        target_pitch = cmd.tail_pitch_cmd * math.radians(14.0) - math.radians(1.5)
                    else:
                        glide = False
                        thr_l = thr_r = max(0.70, base_thr)
                        target_bank = cmd.diff_split * math.radians(22.0)
                        target_pitch = cmd.tail_pitch_cmd * math.radians(14.0) + math.radians(7.0)

                elev_norm = 1.6 * (target_pitch - pitch_rad) - 0.35 * q_rate
                tail_p = max(-self.tail_pitch_max, min(self.tail_pitch_max, elev_norm * self.tail_pitch_max))
                roll_out = 0.9 * (target_bank - roll_rad) - 0.25 * p_rate
                roll_twist = max(-math.radians(6.0), min(math.radians(6.0), 0.85 * roll_out * math.radians(6.0)))
                tail_y = max(-self.tail_yaw_max, min(self.tail_yaw_max, (0.45 * target_bank + 0.3 * roll_out + 0.2 * r_rate) * self.tail_yaw_max))

        elif cmd.mode == "STOOP_PERCH":
            if altitude_agl_m > 4.0:
                # High-speed raptor stoop dive
                glide = True
                fold = 0.78
                tail_spread = 0.15
                splay = 0.2
                target_pitch = math.radians(-22.0)
            else:
                # Zufferey 2022 pitch-up flare + talon deploy
                glide = False
                thr_l = thr_r = 0.0
                fold = 0.0
                tail_spread = 1.0
                splay = 1.0
                target_pitch = math.radians(28.0)
            elev_norm = 1.8 * (target_pitch - pitch_rad) - 0.30 * q_rate
            tail_p = max(-self.tail_pitch_max, min(self.tail_pitch_max, elev_norm * self.tail_pitch_max))

        # Alula deployment logic
        if cmd.alula_mode == "on":
            alula = 1.0
        elif cmd.alula_mode == "off":
            alula = 0.0
        else:
            alula = 1.0 if (abs(mean_aoa_deg) > 11.5 or cmd.mode == "STOOP_PERCH" and altitude_agl_m <= 4.0) else 0.0

        # Head stabilization gimbal
        if cmd.head_mode == "horizon":
            head_p = max(math.radians(-25.0), min(math.radians(25.0), -pitch_rad))
            head_y = max(math.radians(-30.0), min(math.radians(30.0), -0.4 * roll_rad))
        elif cmd.head_mode == "turn":
            head_p = max(math.radians(-25.0), min(math.radians(25.0), -0.7 * pitch_rad))
            head_y = max(math.radians(-35.0), min(math.radians(35.0), 0.7 * tail_y))
        else:
            head_p = math.radians(max(-30.0, min(30.0, cmd.head_pitch_deg)))
            head_y = math.radians(max(-40.0, min(40.0, cmd.head_yaw_deg)))

        gear_target = 1.0 if (cmd.gear_deploy or (cmd.mode == "STOOP_PERCH" and altitude_agl_m < 4.5)) else 0.0

        return ActuatorTargets(
            throttle_l=thr_l,
            throttle_r=thr_r,
            phase_offset_rad=math.radians(cmd.phase_offset_deg),
            glide_lock=glide,
            wing_fold=fold,
            twist_bias_rad=math.radians(cmd.twist_bias_deg),
            feather_splay=splay,
            alula_deploy=alula,
            tail_pitch_rad=tail_p,
            tail_yaw_rad=tail_y,
            tail_spread=tail_spread,
            gear_target=gear_target,
            head_pitch_rad=head_p,
            head_yaw_rad=head_y,
            cg_slide_m=max(-0.025, min(0.025, cmd.cg_slide_mm * 1e-3)),
            roll_twist_rad=roll_twist,
        )
