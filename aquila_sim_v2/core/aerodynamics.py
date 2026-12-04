"""Unsteady Modified DeLaurier Blade-Element Aerodynamics for Project Aquila Orni-2."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

import numpy as np


@dataclass
class AeroOutput:
    """Net forces/moments in MuJoCo body frame (+X forward, +Y left, +Z up) plus visualization data."""

    force_body_n: np.ndarray
    moment_body_nm: np.ndarray
    lift_n: float
    thrust_n: float
    drag_n: float
    net_thrust_n: float
    wing_torque_l_nm: float
    wing_torque_r_nm: float
    mean_aoa_deg: float
    strouhal: float
    cl_effective: float
    cd_effective: float
    strip_forces_world: np.ndarray  # Shape (2*N, 3) for Stage 3 live vectors
    strip_aoa_deg: np.ndarray       # Shape (2*N,) for Stage 3 pressure/AoA heatmap
    force_wing_l_body_n: np.ndarray | None = None
    torque_wing_l_hinge_nm: np.ndarray | None = None
    force_wing_r_body_n: np.ndarray | None = None
    torque_wing_r_hinge_nm: np.ndarray | None = None
    force_tail_body_n: np.ndarray | None = None
    torque_tail_pivot_nm: np.ndarray | None = None
    force_fuse_body_n: np.ndarray | None = None


class UnsteadyOrnithopterAero:
    """
    24-strip-per-wing DeLaurier Modified Strip Theory + P6-P10 Tucker tip-slot diffuser
    + Fan & Mulleners (2024) wing-fold/camber morphing + 3-DOF raptor tail + ground effect.
    """

    def __init__(self, specs: Mapping[str, object]) -> None:
        af = specs["airframe"]      # type: ignore[index]
        wg = specs["wing"]          # type: ignore[index]
        emp = specs["empennage"]    # type: ignore[index]
        aero = specs["aerodynamics"]  # type: ignore[index]

        self.n_strips = int(aero["blade_elements_per_wing"])
        self.half_span_mov = float(wg["semi_span_moving_m"])
        self.y_hinge = float(wg["hinge_y_offset_m"])
        self.x_hinge_ned = float(wg["hinge_x_ned_m"])
        self.c_root = float(wg["root_chord_m"])
        self.c_tip = float(wg["tip_chord_m"])
        self.mac = float(wg["mac_exact_m"])
        self.s_ref = float(wg["area_total_geom_m2"])
        self.ar_base = float(wg["aspect_ratio_geom"])
        self.cant_rad = math.radians(float(wg["glenohumeral_forward_cant_deg"]))
        self.dihedral_bias_rad = math.radians(float(wg["root_dihedral_bias_deg"]))
        self.root_inc_rad = math.radians(float(wg["root_incidence_deg"]))
        self.washout_tip_rad = math.radians(float(wg["static_washout_tip_deg"]))

        self.e_closed = float(wg["slotted_primaries"]["tucker_span_efficiency_closed"])  # type: ignore[index]
        self.e_slotted = float(wg["slotted_primaries"]["tucker_span_efficiency_slotted"])  # type: ignore[index]
        self.max_fold = float(wg["morphing"]["max_fold_fraction"])  # type: ignore[index]

        self.cl_alpha = float(aero["cl_alpha_per_rad"])
        self.cl0 = float(aero["cl0_cambered"])
        self.cd0_wing = float(aero["cd0_wing"])
        self.alpha_stall = math.radians(float(aero["alpha_stall_deg"]))
        self.eta_s = float(aero["leading_edge_suction_eta"])
        self.twist_gain = float(aero["aeroelastic_twist_gain"])
        self.vent_factor = float(aero["upstroke_venting_drag_factor"])

        self.s_fuse = float(af["fuselage_frontal_area_m2"])
        self.cd_fuse = float(af["fuselage_cd0"])
        self.com_x_ned = float(af["com_ned_m"]["x"])  # type: ignore[index]
        self.com_z_ned = float(af["com_ned_m"]["z"])  # type: ignore[index]
        self.mass_kg = float(af["total_mass_kg"])
        self.g = float(af["gravity_m_s2"])

        self.tail_arm = float(emp["tail_arm_m"])
        self.tail_cla = float(emp["cla_per_rad"])
        self.tail_area_min = float(emp["area_min_m2"])
        self.tail_area_max = float(emp["area_max_m2"])
        self.tail_area_nom = float(emp["area_nominal_m2"])
        self.downwash_factor = float(emp["downwash_factor"])

        # Precompute normalized strip stations s in (0, 1) along moving wing span
        self.s_norm = (np.arange(self.n_strips) + 0.5) / self.n_strips
        self.dr_base = self.half_span_mov / self.n_strips
        self.chords = self.c_root - (self.c_root - self.c_tip) * self.s_norm

    def compute(
        self,
        vel_air_body: np.ndarray,
        omega_body: np.ndarray,
        flap_l: float,
        flap_dot_l: float,
        flap_ddot_l: float,
        flap_r: float,
        flap_dot_r: float,
        flap_ddot_r: float,
        flap_freq_hz: float,
        fold_frac: float,
        twist_bias_rad: float,
        feather_splay: float,
        alula_deploy: float,
        tail_pitch_rad: float,
        tail_yaw_rad: float,
        tail_spread: float,
        cg_slide_m: float,
        altitude_agl_m: float,
        rho: float,
        roll_twist_rad: float = 0.0,
        tail_roll_rad: float = 0.0,
        fold_frac_r: float | None = None,
        leg_retract_frac: float = 0.0,
    ) -> AeroOutput:
        """
        Compute instantaneous 6-DOF aerodynamic forces & moments in MuJoCo body frame:
        +X = Forward (nose), +Y = Port (left wing), +Z = Up.
        """
        u, v, w = float(vel_air_body[0]), float(vel_air_body[1]), float(vel_air_body[2])
        p, q, r_rate = float(omega_body[0]), float(omega_body[1]), float(omega_body[2])

        v_mag = math.sqrt(u * u + v * v + w * w)
        v_eff_ref = max(v_mag, 0.8)

        # Effective CoM shift from sliding battery rail (145 g / 950 g)
        dx_com_shift = -(0.145 / self.mass_kg) * cg_slide_m  # +cg_slide forward -> -x_ned -> +x_mj
        z_hinge_body = self.com_z_ned  # Hinge above CoM (>0 since Z_com_ned=+11.5mm below hinge)
        com_x_eff_ned = self.com_x_ned - dx_com_shift

        # Effective span under per-wing fold:
        # 0..0.76 preserves active flapping upstroke tuck, M-swoop, & turn asymmetry (Fan & Mulleners 0..max_fold=0.30);
        # 0.76..1.00 is full wing closure against flanks (collapses wing area & lift by 95%).
        raw_fold_l = max(0.0, min(1.0, fold_frac))
        raw_fold_r = max(0.0, min(1.0, fold_frac if fold_frac_r is None else fold_frac_r))

        def _fold_map(raw_f: float) -> tuple[float, float]:
            if raw_f <= 0.76:
                return raw_f * self.max_fold, 1.0
            t_close = (raw_f - 0.76) / 0.24
            base_f = 0.76 * self.max_fold
            eff_f = base_f + (0.94 - base_f) * t_close
            open_eff = max(0.05, 1.0 - 0.95 * (t_close ** 1.20))
            return eff_f, open_eff

        fold_l, open_eff_l = _fold_map(raw_fold_l)
        fold_r, open_eff_r = _fold_map(raw_fold_r)
        fold = 0.5 * (fold_l + fold_r)
        span_scale = max(0.06, 1.0 - fold)
        b_eff = 2.0 * (self.y_hinge + self.half_span_mov * span_scale)
        s_eff = max(0.025, self.s_ref * (1.0 - 0.88 * fold))
        ar_eff = (b_eff * b_eff) / s_eff

        # Ground effect reduction in induced drag & slight lift boost when h < b
        h_norm = max(0.08, altitude_agl_m / max(b_eff, 0.5))
        ge_factor = 1.0 + 0.24 * math.exp(-3.2 * h_norm) if h_norm < 1.5 else 1.0

        # Reduced frequency & Theodorsen magnitude attenuation C(k)
        omega_f = 2.0 * math.pi * max(flap_freq_hz, 0.0)
        k_red = (omega_f * self.mac) / (2.0 * max(v_eff_ref, 2.5))
        c_k = 0.50 + 0.50 / (1.0 + 2.3 * k_red) if flap_freq_hz > 0.1 else 1.0

        # Alula delays stall angle by up to +4.5 deg
        stall_angle = self.alpha_stall + math.radians(4.5) * max(0.0, min(1.0, alula_deploy))
        # Tucker slotted tip efficiency (0.82 -> 0.96)
        e_oswald = self.e_closed + (self.e_slotted - self.e_closed) * max(0.0, min(1.0, feather_splay))

        f_body = np.zeros(3, dtype=float)
        m_body = np.zeros(3, dtype=float)
        f_wing_l = np.zeros(3, dtype=float)
        m_wing_l_h = np.zeros(3, dtype=float)
        f_wing_r = np.zeros(3, dtype=float)
        m_wing_r_h = np.zeros(3, dtype=float)
        x_hinge_b = self.com_x_ned - self.x_hinge_ned  # +0.042 m
        strip_forces = np.zeros((2 * self.n_strips, 3), dtype=float)
        strip_aoa = np.zeros(2 * self.n_strips, dtype=float)

        wing_torque_l = 0.0
        wing_torque_r = 0.0
        v_xz_pre = math.hypot(u, w)
        eu_x_pre = (u / v_xz_pre) if v_xz_pre > 0.35 else 1.0
        eu_z_pre = (w / v_xz_pre) if v_xz_pre > 0.35 else 0.0
        d_wing_sum = 0.0
        aoa_sum = 0.0

        # Integrate Left (+Y in MuJoCo) and Right (-Y in MuJoCo) wings
        for side_idx, (side_sign, flap, flap_dot, flap_ddot, fold_side, open_eff) in enumerate(
            [
                (+1.0, flap_l, flap_dot_l, flap_ddot_l, fold_l, open_eff_l),
                (-1.0, flap_r, flap_dot_r, flap_ddot_r, fold_r, open_eff_r),
            ]
        ):
            phi = flap + self.dihedral_bias_rad
            cos_phi = math.cos(phi)
            sin_phi = math.sin(phi)

            for i in range(self.n_strips):
                s = float(self.s_norm[i])
                # Outer wing folds inward when fold_side > 0
                r_local = s * self.half_span_mov * (1.0 - fold_side * (0.4 + 0.6 * s))
                dr = self.dr_base * (1.0 - fold_side * (0.4 + 0.6 * s))
                chord = float(self.chords[i]) * (0.40 + 0.60 * open_eff)
                da = chord * dr

                # Aerodynamic Center (AC) shifts aft during stall separation (0.25c -> 0.38c) for real nose-down stall break
                x_ac_ned = 0.055 * s + 0.25 * chord + 0.04 * fold_side * s
                y_arm = side_sign * (self.y_hinge + r_local * cos_phi)
                z_arm = z_hinge_body + r_local * sin_phi

                # Relative air velocity experienced by strip (freestream - body_rot - flap_plunge)
                x_arm_pre = (self.com_x_ned - x_ac_ned) + dx_com_shift + r_local * math.sin(self.cant_rad) * sin_phi
                u_rel = u + q * z_arm - r_rate * y_arm
                w_flap = r_local * flap_dot
                w_inflow = -w - p * y_arm + q * x_arm_pre - w_flap

                v_strip_sq = u_rel * u_rel + w_inflow * w_inflow + 0.15 * v * v
                v_strip = math.sqrt(v_strip_sq)
                gamma_inflow = math.atan2(w_inflow, max(u_rel, 0.4)) if v_strip > 0.30 else 0.0
                # Smoothly gate out phantom static circulation lift below 0.75 m/s when wings are still
                circ_gate = 1.0 if flap_freq_hz >= 0.25 else min(1.0, max(0.0, (v_strip - 0.35) / 0.55) ** 2)

                # Local pitch angle: root incidence + static washout + dynamic aeroelastic twist + pilot bias
                twist_dyn = self.twist_gain * w_flap * s
                # Smooth upstroke blend during active flapping (>0.5 Hz); keep verified steady 0 Hz aero unchanged
                up_frac = max(0.0, min(1.0, flap_dot / 0.35)) if flap_freq_hz >= 0.5 else (0.0 if flap_dot <= 0.0 else 1.0)
                camber_shift = 0.045 - 0.033 * up_frac
                theta_geom = (
                    self.root_inc_rad
                    + self.washout_tip_rad * s
                    + twist_dyn
                    + (twist_bias_rad + side_sign * roll_twist_rad) * s
                )

                alpha = gamma_inflow + theta_geom
                if flap_freq_hz >= 0.5:
                    upstroke_vent = 1.0 - (0.52 * max(0.0, min(1.0, feather_splay)) * max(0.0, min(1.0, (flap_dot - 0.15) / 0.25)))
                else:
                    upstroke_vent = 1.0 - (0.52 * max(0.0, min(1.0, feather_splay)) * (1.0 if flap_dot > 0.2 else 0.0))

                # Sectional Cl, Cd with dynamic flapping LEV vs sharp low-Re static stall breakdown
                abs_a = abs(alpha)
                stall_sep = 0.0
                if abs_a <= stall_angle:
                    cl_circ = (self.cl0 * (camber_shift / 0.045) + self.cl_alpha * alpha) * c_k * upstroke_vent
                    cl = cl_circ * ge_factor * open_eff * circ_gate
                    cd_ind = (cl * cl) / (math.pi * max(ar_eff, 2.0) * e_oswald * ge_factor)
                    prof_scale = 1.0 + (self.vent_factor + 0.58 * (1.0 - feather_splay) - 1.0) * up_frac
                    cd_prof = self.cd0_wing * prof_scale
                    cd = cd_prof + cd_ind
                    # Leading-edge suction propulsion requires active plunge/flapping motion AND unfolded span
                    suction_act = min(1.0, max(flap_freq_hz / 0.8, abs(flap_dot) / 0.6)) * open_eff
                    cs = suction_act * self.eta_s * 2.0 * math.pi * (alpha * alpha) * (0.65 if s > 0.3 else 0.35)
                else:
                    blend = min(1.0, (abs_a - stall_angle) / math.radians(16.0))
                    # Static gliding wings (0 Hz) lose lift cleanly past stall; active flapping (3-4 Hz) retains transient LEV
                    lev_frac = min(1.0, max(0.0, (flap_freq_hz - 0.5) / 1.8))
                    stall_sep = blend * (1.0 - 0.65 * lev_frac)
                    cl_att = (self.cl0 + self.cl_alpha * math.copysign(stall_angle, alpha)) * c_k
                    cl_post_amp = 0.76 + 0.70 * lev_frac
                    atten = max(0.42, math.cos(0.68 * alpha)) if lev_frac < 0.25 else 1.0
                    cl_post = cl_post_amp * math.sin(2.0 * alpha) * atten
                    cl = ((1.0 - blend) * cl_att + blend * cl_post) * upstroke_vent * open_eff * circ_gate
                    cd = (0.045 + (1.42 + 0.22 * (1.0 - lev_frac)) * (math.sin(alpha) ** 2))
                    cs = 0.0

                x_arm = x_arm_pre - (0.012 * stall_sep * chord)

                q_dyn = 0.5 * rho * v_strip_sq
                dl = q_dyn * da * cl
                dd = q_dyn * da * cd
                dt_suction = q_dyn * da * cs

                # Apparent (added) mass normal force opposes wing acceleration (+Z up when ddot_phi < 0)
                a_z_flap = r_local * flap_ddot
                df_app_z = -(math.pi / 4.0) * rho * (chord * chord) * a_z_flap * dr

                # Resolve into body axes (+X forward, +Z up)
                df_x = dl * math.sin(gamma_inflow) - dd * math.cos(gamma_inflow) + dt_suction * math.cos(theta_geom)
                df_z = dl * math.cos(gamma_inflow) + dd * math.sin(gamma_inflow) + df_app_z
                df_y = -0.04 * q_dyn * da * (v / max(v_strip, 1.0))

                f_body[0] += df_x
                f_body[1] += df_y
                f_body[2] += df_z
                d_wing_sum += dd * (math.cos(gamma_inflow) * eu_x_pre - math.sin(gamma_inflow) * eu_z_pre)

                # Moments about CoM: M = r x F
                m_body[0] += y_arm * df_z - z_arm * df_y
                m_body[1] += z_arm * df_x - x_arm * df_z
                m_body[2] += x_arm * df_y - y_arm * df_x

                # Per-wing forces & moments about wing hinge (for true MuJoCo rigid wing body loading)
                rx_h = x_arm - x_hinge_b
                ry_h = y_arm - side_sign * self.y_hinge
                rz_h = z_arm - z_hinge_body
                if side_idx == 0:
                    f_wing_l[0] += df_x; f_wing_l[1] += df_y; f_wing_l[2] += df_z
                    m_wing_l_h[0] += ry_h * df_z - rz_h * df_y
                    m_wing_l_h[1] += rz_h * df_x - rx_h * df_z
                    m_wing_l_h[2] += rx_h * df_y - ry_h * df_x
                else:
                    f_wing_r[0] += df_x; f_wing_r[1] += df_y; f_wing_r[2] += df_z
                    m_wing_r_h[0] += ry_h * df_z - rz_h * df_y
                    m_wing_r_h[1] += rz_h * df_x - rx_h * df_z
                    m_wing_r_h[2] += rx_h * df_y - ry_h * df_x

                # Hinge reaction torque resisting flapping (circulatory/profile lift only; added-mass is in powertrain inertia)
                df_z_circ = dl * math.cos(gamma_inflow) + dd * math.sin(gamma_inflow)
                hinge_torque = -r_local * df_z_circ
                if side_idx == 0:
                    wing_torque_l += hinge_torque
                else:
                    wing_torque_r += hinge_torque

                idx_g = side_idx * self.n_strips + i
                strip_forces[idx_g, 0] = df_x
                strip_forces[idx_g, 1] = df_y
                strip_forces[idx_g, 2] = df_z
                strip_aoa[idx_g] = math.degrees(alpha)
                aoa_sum += math.degrees(alpha)

        # 2. 4-DOF Raptor Fan Tail (Pitch, Yaw, Roll/Bank-Twist, Spread Area)
        # Convention: +tail_pitch_rad = trailing edge UP -> reduces tail AoA -> nose-UP (-M_y)
        #             +tail_yaw_rad   = deflects airflow so tail sees -beta -> +Y side force -> yaw RIGHT (-M_z)
        #             +tail_roll_rad  = tilts fanned tail clockwise around +X (right wing down) -> tilts tail normal +Y
        spread = max(0.0, min(1.0, tail_spread))
        s_tail = self.tail_area_min + spread * (self.tail_area_max - self.tail_area_min)
        cr_t = math.cos(tail_roll_rad)
        sr_t = math.sin(tail_roll_rad)
        v_tail = v * cr_t + w * sr_t
        w_tail = w * cr_t - v * sr_t
        alpha_tail = math.atan2(-w_tail, max(u, 1.0)) * self.downwash_factor - tail_pitch_rad
        beta_tail = math.atan2(v_tail, max(u, 1.0)) - tail_yaw_rad

        q_tail = 0.5 * rho * (v_mag * v_mag)
        f_n_tail = q_tail * s_tail * self.tail_cla * math.sin(alpha_tail) * math.cos(alpha_tail)
        f_s_tail = -q_tail * s_tail * 1.15 * math.sin(beta_tail)
        # Rotate tail plane forces back from banked tail frame into MuJoCo body frame (+X, +Y, +Z)
        l_tail = f_n_tail * cr_t - f_s_tail * sr_t
        y_tail = f_n_tail * sr_t + f_s_tail * cr_t
        # Genuine dihedral/fanned tail roll authority (scales with airspeed^2, area, fan span, and tail twist!)
        m_tail_roll = q_tail * s_tail * (0.28 + 0.16 * spread) * 0.24 * math.sin(tail_roll_rad)
        d_tail = q_tail * s_tail * (0.032 + 0.95 * (math.sin(alpha_tail) ** 2 + 0.5 * math.sin(beta_tail) ** 2))

        f_tail = np.array([-d_tail, y_tail, l_tail], dtype=float)
        m_tail = np.array([m_tail_roll, 0.08 * l_tail, -0.08 * y_tail], dtype=float)  # Tail AC (-0.08m aft of gimbal)

        f_body[0] -= d_tail
        f_body[1] += y_tail
        f_body[2] += l_tail

        x_tail = -self.tail_arm - dx_com_shift
        m_body[0] += m_tail_roll
        m_body[1] += -x_tail * l_tail
        m_body[2] += x_tail * y_tail

        # 3. Parasitic Fuselage + Extended Landing-Gear Drag
        leg_drag_scale = 1.0 + 0.14 * (1.0 - max(0.0, min(1.0, leg_retract_frac)))
        f_fuse = np.zeros(3, dtype=float)
        d_fuse = 0.5 * rho * (v_mag ** 2) * self.s_fuse * self.cd_fuse * leg_drag_scale
        if v_mag > 0.05:
            f_fuse[0] = -d_fuse * (u / v_mag)
            f_fuse[1] = -d_fuse * (v / v_mag)
            f_fuse[2] = -d_fuse * (w / v_mag)
            f_body += f_fuse

        q_ref = 0.5 * rho * max(v_eff_ref, 1.0) ** 2 * s_eff
        tip_exc = 2.0 * self.half_span_mov * span_scale * math.sin(math.radians(27.5))
        strouhal = (flap_freq_hz * tip_exc) / max(v_eff_ref, 1.0)

        # True wind-axis Lift, Drag & Net Propulsive Thrust (eliminates fake positive thrust in motor-off glide!)
        v_xz = math.hypot(u, w)
        if v_xz > 0.35:
            eu_x, eu_z = u / v_xz, w / v_xz
            el_x, el_z = -eu_z, eu_x
            lift_wind = float(f_body[0] * el_x + f_body[2] * el_z)
            f_wind_x = float(f_body[0] * eu_x + f_body[2] * eu_z)
        else:
            lift_wind = float(f_body[2])
            f_wind_x = float(f_body[0])

        if flap_freq_hz < 0.1:
            drag_wind = max(0.0, -f_wind_x)
            thrust_wind = 0.0
        else:
            drag_wind = max(0.0, float(d_wing_sum + d_tail + d_fuse))
            thrust_wind = float(f_wind_x + drag_wind)  # Gross propulsive thrust so Thrust - Drag == f_wind_x

        return AeroOutput(
            force_body_n=f_body,
            moment_body_nm=m_body,
            lift_n=lift_wind,
            thrust_n=thrust_wind,
            drag_n=drag_wind,
            net_thrust_n=f_wind_x,
            wing_torque_l_nm=wing_torque_l,
            wing_torque_r_nm=wing_torque_r,
            mean_aoa_deg=aoa_sum / (2.0 * self.n_strips),
            strouhal=strouhal,
            cl_effective=lift_wind / max(q_ref, 1e-3),
            cd_effective=drag_wind / max(q_ref, 1e-3),
            strip_forces_world=strip_forces,
            strip_aoa_deg=strip_aoa,
            force_wing_l_body_n=f_wing_l,
            torque_wing_l_hinge_nm=m_wing_l_h,
            force_wing_r_body_n=f_wing_r,
            torque_wing_r_hinge_nm=m_wing_r_h,
            force_tail_body_n=f_tail,
            torque_tail_pivot_nm=m_tail,
            force_fuse_body_n=f_fuse,
        )
