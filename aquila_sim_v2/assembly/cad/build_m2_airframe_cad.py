"""
Milestone 2 Parametric Airframe & Wing CAD Exporter (< 0.4 s runtime).
Reuses Milestone 1 involute gears & 4-bar links, adds:
  - Stepped cambered eagle airfoils (inner wing 300->230 mm chord, outer wing 230->160 mm chord)
  - Leading-edge alula slot winglet & P6-P10 separated slotted primary feathers (1.500 m total span)
  - Streamlined carbon raptor chassis keel, 3S 1300mAh LiPo battery pack, and nose canopy shell
Generates `aquila_sim_v2/assembly/mjcf/aquila_m2_windtunnel.xml`.
"""
from __future__ import annotations

import math
from pathlib import Path

from .build_m1_drivetrain_cad import (
    ASSEMBLY_DIR,
    _bar_between_yz,
    _box,
    _cylinder_yz,
    _write_obj,
    build_all_drivetrain_meshes,
)

M2_MESH_DIR = ASSEMBLY_DIR / "meshes" / "airframe"


def _camber_airfoil_section(chord: float, thickness_ratio: float = 0.09, camber: float = 0.045, n_pts: int = 16) -> list[tuple[float, float]]:
    """
    Generate closed 2D airfoil loop (dx_from_le_positive_fwd_neg_aft, dz_up) centered at LE = 0.
    Upper surface sweeps LE -> TE, lower surface sweeps TE -> LE (CCW in XZ).
    """
    pts: list[tuple[float, float]] = []
    # Upper surface: s = 0 (LE) -> 1 (TE)
    for i in range(n_pts):
        beta = math.pi * i / (n_pts - 1)
        xc = 0.5 * (1.0 - math.cos(beta))  # Cosine spacing: dense at LE & TE
        yt = 5.0 * thickness_ratio * (
            0.2969 * math.sqrt(max(xc, 0.0)) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4
        )
        yc = camber * 4.0 * xc * (1.0 - xc)
        pts.append((-xc * chord, (yc + yt) * chord))
    # Lower surface: TE back to near LE
    for i in range(n_pts - 2, 0, -1):
        beta = math.pi * i / (n_pts - 1)
        xc = 0.5 * (1.0 - math.cos(beta))
        yt = 5.0 * thickness_ratio * (
            0.2969 * math.sqrt(max(xc, 0.0)) - 0.1260 * xc - 0.3516 * xc**2 + 0.2843 * xc**3 - 0.1015 * xc**4
        )
        yc = camber * 4.0 * xc * (1.0 - xc)
        pts.append((-xc * chord, (yc - yt * 0.55) * chord))
    return pts


def _loft_wing_sections(
    sections: list[tuple[float, float, float, float, float]],
    y_sign: float,
) -> tuple[list[tuple[float, float, float]], list[tuple[int, ...]]]:
    """
    Loft watertight wing surface along span.
    Each section: (y_span_abs, x_le_offset, z_offset, chord, incidence_rad).
    Maintains CCW outward normals for both +Y (Left) and -Y (Right).
    """
    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, ...]] = []
    rings: list[list[int]] = []

    for y_abs, x_le, z_off, chord, inc in sections:
        sec_2d = _camber_airfoil_section(chord, thickness_ratio=0.085, camber=0.045, n_pts=14)
        ci, si = math.cos(inc), math.sin(inc)
        ring: list[int] = []
        py = y_sign * y_abs
        for dx, dz in sec_2d:
            # Positive incidence raises LE (+X -> +Z, -X -> -Z)
            rx = dx * ci - dz * si
            rz = dx * si + dz * ci
            ring.append(len(verts))
            verts.append((x_le + rx, py, z_off + rz))
        rings.append(ring)

    n_prof = len(rings[0])
    # Stitch spans cleanly; invert quad order depending on y_sign so normals always face outward
    for s_idx in range(len(rings) - 1):
        r0, r1 = rings[s_idx], rings[s_idx + 1]
        for k in range(n_prof):
            kn = (k + 1) % n_prof
            if y_sign > 0:
                faces.append((r0[k], r1[k], r1[kn], r0[kn]))
            else:
                faces.append((r0[k], r0[kn], r1[kn], r1[k]))

    # End caps (root & tip)
    for is_tip, r in [(False, rings[0]), (True, rings[-1])]:
        cx = sum(verts[i][0] for i in r) / n_prof
        cy = verts[r[0]][1]
        cz = sum(verts[i][2] for i in r) / n_prof
        cid = len(verts)
        verts.append((cx, cy, cz))
        flip = is_tip ^ (y_sign < 0)
        for k in range(n_prof):
            kn = (k + 1) % n_prof
            if flip:
                faces.append((cid, r[kn], r[k]))
            else:
                faces.append((cid, r[k], r[kn]))

    return verts, faces


def _add_quill_feather(
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, ...]],
    y0: float,
    x0: float,
    z0: float,
    dy: float,
    dx: float,
    dz: float,
    chord: float = 0.032,
) -> None:
    """Add thin tapered primary feather blade (`P6-P10`) outward from wrist/carpal hub."""
    len_q = math.sqrt(dx * dx + dy * dy + dz * dz)
    if len_q < 1e-6:
        return
    # Build 2 slender airfoil-like ribbon stations
    hx = 0.5 * chord
    th = 0.0016
    b = len(verts)
    pts0 = [(x0 + hx * 0.4, y0, z0 + th), (x0 - hx * 0.6, y0, z0), (x0 + hx * 0.4, y0, z0 - th), (x0 + hx * 0.55, y0, z0)]
    tx, ty, tz = x0 + dx, y0 + dy, z0 + dz
    hxt = 0.35 * hx
    pts1 = [(tx + hxt, ty, tz + 0.5 * th), (tx - hxt * 1.4, ty, tz), (tx + hxt, ty, tz - 0.5 * th), (tx + hxt * 1.2, ty, tz)]
    verts.extend(pts0 + pts1)
    y_pos = dy >= 0
    for k in range(4):
        kn = (k + 1) % 4
        if y_pos:
            faces.append((b + k, b + 4 + k, b + 4 + kn, b + kn))
        else:
            faces.append((b + k, b + kn, b + 4 + kn, b + 4 + k))
    faces.append((b + 0, b + 1, b + 2, b + 3) if not y_pos else (b + 3, b + 2, b + 1, b + 0))
    faces.append((b + 4, b + 5, b + 6, b + 7) if y_pos else (b + 7, b + 6, b + 5, b + 4))


def build_all_airframe_meshes() -> dict[str, Path]:
    build_all_drivetrain_meshes()
    M2_MESH_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}

    for side, s, x_hinge_off in [("L", +1.0, -0.012), ("R", -1.0, +0.012)]:
        # 1. Shoulder Rocker Yoke + Inner Spar Interface (keeps M1 horn + sleek stub ending at twist cuff)
        v_rk, f_rk = [], []
        _bar_between_yz(0.0, 0.0050, 0.0, 0.0, -s * 0.039916, -0.020779, 0.0075, v_rk, f_rk)
        _cylinder_yz(-0.006, +0.006, 0.0058, 0.0, 0.0, 20, v_rk, f_rk)
        _bar_between_yz(x_hinge_off, 0.0060, 0.0, 0.0, s * 0.030, 0.0, 0.0070, v_rk, f_rk)
        p_rk = M2_MESH_DIR / f"rocker_cuff_{side}.obj"
        _write_obj(p_rk, v_rk, f_rk)
        out[p_rk.name] = p_rk

        # 2. Cambered Inner Wing (`span 280 mm`, chord `300 mm -> 230 mm`, symmetrical X aligned regardless of stagger!)
        # Local origin at shoulder cuff (x = x_hinge_off aligns LE forward of O4 datum cleanly!)
        sec_in = [
            (0.010, x_hinge_off + 0.048, 0.000, 0.300, math.radians(2.5)),
            (0.140, x_hinge_off + 0.042, 0.004, 0.265, math.radians(1.5)),
            (0.280, x_hinge_off + 0.034, 0.005, 0.230, math.radians(0.5)),
        ]
        v_wi, f_wi = _loft_wing_sections(sec_in, s)
        # Stepped carbon main tube along 15% chord
        _box(x_hinge_off - 0.005, x_hinge_off + 0.005, min(0.005 * s, 0.280 * s), max(0.005 * s, 0.280 * s), -0.0045, +0.0045, v_wi, f_wi)
        p_wi = M2_MESH_DIR / f"wing_inner_{side}.obj"
        _write_obj(p_wi, v_wi, f_wi)
        out[p_wi.name] = p_wi

        # 3. Leading-Edge Alula Thumb Winglet (`65 mm x 35 mm` attached near wrist)
        sec_al = [
            (0.000, +0.025, 0.003, 0.042, math.radians(12.0)),
            (0.065, +0.012, 0.006, 0.026, math.radians(8.0)),
        ]
        v_al, f_al = _loft_wing_sections(sec_al, s)
        p_al = M2_MESH_DIR / f"alula_{side}.obj"
        _write_obj(p_al, v_al, f_al)
        out[p_al.name] = p_al

        # 4. Cambered Outer Wing + P6-P10 Separated Slotted Primary Feathers (`280->700 mm`, total half-span `750 mm`)
        sec_out = [
            (0.000, +0.034, 0.005, 0.230, math.radians(0.5)),
            (0.130, +0.020, 0.004, 0.195, math.radians(-0.5)),
            (0.260, +0.000, 0.002, 0.160, math.radians(-1.8)),
        ]
        v_wo, f_wo = _loft_wing_sections(sec_out, s)
        # 5 Slotted Emarginated Primaries P10 (LE outer) -> P6 (trailing fan), reaching y = 0.420 (total span 1.500 m!)
        for k in range(5):
            ang_sweep = math.radians(-6.0 + k * 10.5)
            q_len = 0.165 - k * 0.007
            y_st = 0.252 - k * 0.011
            x_st = -0.012 - k * 0.024
            _add_quill_feather(
                v_wo, f_wo,
                y0=s * y_st, x0=x_st, z0=0.002,
                dy=s * q_len * math.cos(ang_sweep),
                dx=-q_len * math.sin(ang_sweep),
                dz=0.009 * (2 - k),
                chord=0.030 - 0.002 * k,
            )
        p_wo = M2_MESH_DIR / f"wing_outer_{side}.obj"
        _write_obj(p_wo, v_wo, f_wo)
        out[p_wo.name] = p_wo

    # 5. Streamlined Aerodynamic Fuselage Frame (smooth tapered nose cone, lower keel, battery rails, tail boom)
    v_fus, f_fus = [], []
    # Smooth tapered forebody nose & beak fairing (+0.068 .. +0.235)
    _cylinder_yz(+0.068, +0.165, 0.022, 0.0, -0.032, 20, v_fus, f_fus)
    _box(+0.160, +0.215, -0.013, +0.013, -0.041, -0.022, v_fus, f_fus)
    _box(+0.215, +0.248, -0.005, +0.005, -0.038, -0.027, v_fus, f_fus)
    # Twin Lower Outer Skid Rails (X = -0.290 .. +0.070, Y = +/-0.036, Z = -0.095 -> well below Z=-90mm gears!)
    for sy in (-1.0, +1.0):
        _box(-0.290, +0.070, sy * 0.034 - 0.003, sy * 0.034 + 0.003, -0.098, -0.092, v_fus, f_fus)
    # Rear Tail Boom Spar (X = -0.320 .. -0.022, Z = -0.012 .. -0.004 — sits cleanly above battery bay!)
    _box(-0.320, -0.022, -0.010, +0.010, -0.012, -0.004, v_fus, f_fus)
    # Cross-Bulkhead Behind Gearboxes at X = -0.022 connecting O4 pillars & lower rails
    _box(-0.026, -0.020, -0.052, +0.052, -0.098, -0.088, v_fus, f_fus)
    # Battery Guide Rail Bars along X = -0.118 .. -0.030, Z = -0.054, Y = +/-0.021
    for sy in (-1.0, +1.0):
        _box(-0.120, -0.028, sy * 0.021 - 0.0025, sy * 0.021 + 0.0025, -0.057, -0.051, v_fus, f_fus)
    p_fus = M2_MESH_DIR / "fuselage_frame.obj"
    _write_obj(p_fus, v_fus, f_fus)
    out[p_fus.name] = p_fus

    # 6. Physical 3S 1300mAh LiPo Battery Brick (72 x 34 x 24 mm centered at origin + aluminum slider sled)
    v_bat, f_bat = [], []
    _box(-0.036, +0.036, -0.017, +0.017, -0.012, +0.012, v_bat, f_bat)
    _box(-0.030, +0.030, -0.021, +0.021, -0.015, -0.011, v_bat, f_bat)
    p_bat = M2_MESH_DIR / "battery_3s_pack.obj"
    _write_obj(p_bat, v_bat, f_bat)
    out[p_bat.name] = p_bat

    # 7. Wind-Tunnel Pitch Stabilizer Tailplate (tilts with Tail_Trim actuator until full 12-feather M3 tail)
    v_tp, f_tp = [], []
    _box(-0.140, 0.000, -0.130, +0.130, -0.002, +0.002, v_tp, f_tp)
    p_tp = M2_MESH_DIR / "tail_trim_vane.obj"
    _write_obj(p_tp, v_tp, f_tp)
    out[p_tp.name] = p_tp

    return out


def write_airframe_windtunnel_mjcf(mjcf_out: Path | None = None) -> Path:
    """
    Generate modular MJCF `aquila_m2_windtunnel.xml`:
    Mount full 0.950 kg airframe (drivetrain + 145 g sliding battery + flexing XT60 cables + 1.50 m morphing wings)
    onto a smooth 3-DOF wind-tunnel test post (Vertical Lift Heave + Pitch Tilt + Roll) so lift, thrust,
    and CG shift pitch trim can be tested interactively & verified rigorously before adding RAVEN legs.
    """
    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "aquila_m2_windtunnel.xml")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bays = []
    for side, s, x_s1, x_s2, x_crk in [
        ("l", +1.0, +0.0275, +0.0205, +0.0120),
        ("r", -1.0, +0.0025, -0.0045, -0.0120),
    ]:
        ym, zm = s * 0.028000, -0.0288574
        yl, zl = s * 0.016500, -0.0427048
        yc, zc = s * 0.010084, -0.0650000
        ys, zs = s * 0.050000, 0.0000000

        phi1 = math.atan2(zl - zm, yl - ym)
        q12_0, q60_0 = phi1, phi1 + math.pi + math.pi / 60.0
        phi2 = math.atan2(zc - zl, yc - yl)
        q10_0, q48_0 = phi2, phi2 + math.pi + math.pi / 48.0

        ax_flap = "1 0 0" if side == "l" else "-1 0 0"
        ax_twist = "0 1 0" if side == "l" else "0 -1 0"
        ax_fold = "0 0 -1" if side == "l" else "0 0 1"     # +fold sweeps outer wing AFT (-X)
        ax_alula = "0 1 0" if side == "l" else "0 -1 0"
        dx_s2_crk = x_s2 - x_crk
        dx_s1_s2 = x_s1 - x_s2
        x_fw = x_s1 + 0.0055
        y_fw_mid = s * 0.0300
        y_fw_half = 0.0220
        x_sh_col = +0.0040 if side == "l" else -0.0200
        x_wing_off = -0.0120 if side == "l" else +0.0120  # Aligns both L/R wings at symmetric X!

        def _bridge(x0: float, x1: float, py: float, pz: float, rad: float) -> str:
            cx = 0.5 * (x0 + x1)
            hl = max(0.0015, 0.5 * abs(x1 - x0))
            return f'type="cylinder" size="{rad:.4f} {hl:.4f}" euler="0 1.5707963 0" pos="{cx:.6f} {py:.6f} {pz:.6f}" contype="0" conaffinity="0" group="1"'

        bays.append(f"""      <!-- ==================== {side.upper()} POWERTRAIN + MORPHING WING ==================== -->
      <geom name="firewall_{side}" type="box" size="0.0015 {y_fw_half:.4f} 0.0365" pos="{x_fw:.6f} {y_fw_mid:.6f} -0.0595" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
      <geom name="mount_flange_{side}" type="cylinder" size="0.0145 0.0020" euler="0 1.5707963 0" pos="{x_fw:.6f} {ym:.6f} {zm:.6f}" material="mat_alu" contype="0" conaffinity="0" group="1"/>
      <geom name="mount_lug_{side}" type="box" size="0.0015 0.0085 0.0055" pos="{x_fw:.6f} {s * 0.036:.6f} {zm:.6f}" material="mat_alu" contype="0" conaffinity="0" group="1"/>
      <geom name="stator_{side}" type="mesh" mesh="m_motor_stator" material="mat_copper" pos="{x_s1:.6f} {ym:.6f} {zm:.6f}" contype="0" conaffinity="0" group="1"/>
      <geom name="post_mot_{side}" {_bridge(x_fw, x_s1 + 0.0055, s * 0.0420, zm, 0.0040)} material="mat_ti"/>
      <geom name="brg_lay_{side}" {_bridge(x_fw, x_s1 + 0.0030, yl, zl, 0.0042)} material="mat_alu"/>
      <geom name="brg_o2_{side}" {_bridge(x_fw, x_s2 + 0.0040, yc, zc, 0.0055)} material="mat_alu"/>
      <geom name="sh_col_{side}" type="box" size="0.0030 0.0045 0.0490" pos="{x_sh_col:.6f} {ys:.6f} -0.0490" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
      <geom name="sh_brg_{side}" {_bridge(x_sh_col, x_crk + (0.0030 if side == 'l' else -0.0030), ys, zs, 0.0048)} material="mat_alu"/>
      <geom name="pin_o4_{side}" type="cylinder" size="0.0026 0.0045" euler="0 1.5707963 0" pos="{x_crk:.6f} {ys:.6f} {zs:.6f}" material="mat_steel" contype="0" conaffinity="0" group="1"/>

      <body name="motor_{side}" pos="{x_s1:.6f} {ym:.6f} {zm:.6f}">
        <joint name="motor_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0.016 0 0" mass="0.022" diaginertia="0.000014 0.000010 0.000010"/>
        <geom name="bell_{side}" class="mech_visual" mesh="m_motor_bell" material="mat_bell"/>
        <geom name="mshaft_{side}" class="mech_visual" mesh="m_motor_shaft" material="mat_steel"/>
        <geom name="g12_{side}" class="mech_visual" mesh="m_g12" material="mat_brass" euler="{q12_0:.6f} 0 0"/>
      </body>

      <body name="layshaft_{side}" pos="{x_s2:.6f} {yl:.6f} {zl:.6f}">
        <joint name="layshaft_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0.0035 0 0" mass="0.015" diaginertia="0.000007 0.000004 0.000004"/>
        <geom name="lay_rod_{side}" type="cylinder" size="0.0020 0.0075" euler="0 1.5707963 0" pos="{0.5 * dx_s1_s2:.6f} 0 0" material="mat_steel" contype="0" conaffinity="0" group="1"/>
        <geom name="g60_{side}" class="mech_visual" mesh="m_g60" material="mat_pom" pos="{dx_s1_s2:.6f} 0 0" euler="{q60_0:.6f} 0 0"/>
        <geom name="g10_{side}" class="mech_visual" mesh="m_g10" material="mat_steel" pos="0 0 0" euler="{q10_0:.6f} 0 0"/>
      </body>

      <body name="crank_{side}" pos="{x_crk:.6f} {yc:.6f} {zc:.6f}">
        <joint name="crank_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0.004 0 -0.008" mass="0.024" diaginertia="0.000016 0.000011 0.000011"/>
        <geom name="crk_rod_{side}" type="cylinder" size="0.0040 0.0080" euler="0 1.5707963 0" pos="{0.5 * dx_s2_crk:.6f} 0 0" material="mat_steel" contype="0" conaffinity="0" group="1"/>
        <geom name="g48_{side}" class="mech_visual" mesh="m_g48" material="mat_alu" pos="{dx_s2_crk:.6f} 0 0" euler="{q48_0:.6f} 0 0"/>
        <geom name="crk_arm_{side}" class="mech_visual" mesh="m_crank" material="mat_ti"/>
        <body name="conrod_{side}" pos="0 0 -0.020779">
          <joint name="conrod_{side}_joint" type="hinge" axis="{ax_flap}"/>
          <inertial pos="0 0 0.0325" mass="0.012" diaginertia="0.000006 0.000006 0.000001"/>
          <geom name="conrod_geom_{side}" class="mech_visual" mesh="m_conrod" material="mat_carbon"/>
        </body>
      </body>

      <!-- Flapping Shoulder Rocker (0 deg at qpos=0? Start at TDC +27.5 deg via initial wing euler) -->
      <body name="rocker_{side}" pos="{x_crk:.6f} {ys:.6f} {zs:.6f}">
        <joint name="rocker_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0 {s * 0.020:.3f} -0.005" mass="0.015" diaginertia="0.00002 0.00001 0.00002"/>
        <geom name="rocker_cuff_{side}" class="mech_visual" mesh="m_rocker_{side}" material="mat_alu"/>

        <!-- Stepped Inner Wing (tilted +27.5 deg at qpos=0 TDC so flap = +27.5 + q_rocker; Active Root Twist Servo) -->
        <body name="wing_inner_{side}" pos="0 {s * 0.025:.4f} 0" euler="{s * 0.4799655:.6f} 0 0">
          <joint name="twist_{side}_joint" type="hinge" axis="{ax_twist}" range="-0.21 0.21" limited="true" damping="0.08"/>
          <inertial pos="{x_wing_off - 0.04:.3f} {s * 0.140:.3f} 0" mass="0.048" diaginertia="0.0012 0.0002 0.0013"/>
          <geom name="wing_in_geom_{side}" class="mech_visual" mesh="m_wing_in_{side}" material="mat_wing_brown"/>

          <!-- Passive/Actuated Leading-Edge Alula Slot (y = 225 mm) -->
          <body name="alula_{side}" pos="{x_wing_off + 0.025:.4f} {s * 0.210:.4f} 0.006">
            <joint name="alula_{side}_joint" type="hinge" axis="{ax_alula}" range="0 0.44" limited="true" damping="0.02"/>
            <inertial pos="0 {s * 0.030:.3f} 0" mass="0.004" diaginertia="0.00001 0.00001 0.00001"/>
            <geom name="alula_geom_{side}" class="mech_visual" mesh="m_alula_{side}" material="mat_wing_tan"/>
          </body>

          <!-- RoboFalcon Wrist-Fold Hinge -> Outer Wing + P6-P10 Separated Primary Feathers -->
          <body name="wing_outer_{side}" pos="{x_wing_off:.4f} {s * 0.280:.4f} 0">
            <joint name="wrist_fold_{side}_joint" type="hinge" axis="{ax_fold}" range="0 0.50" limited="true" damping="0.12"/>
            <inertial pos="-0.04 {s * 0.175:.3f} 0" mass="0.032" diaginertia="0.0016 0.00015 0.0017"/>
            <geom name="wrist_cap_{side}" type="cylinder" size="0.006 0.007" pos="0 0 0" material="mat_ti" contype="0" conaffinity="0" group="1"/>
            <geom name="wing_out_geom_{side}" class="mech_visual" mesh="m_wing_out_{side}" material="mat_wing_tip"/>
          </body>
        </body>
      </body>""")

    xml = f"""<mujoco model="aquila_m2_windtunnel">
  <compiler meshdir="../meshes"/>
  <include file="aquila_defaults.xml"/>

  <asset>
    <material name="mat_wing_brown" rgba="0.32 0.21 0.12 1" specular="0.15" shininess="0.25"/>
    <material name="mat_wing_tan" rgba="0.48 0.34 0.20 1" specular="0.15" shininess="0.25"/>
    <material name="mat_wing_tip" rgba="0.24 0.16 0.10 1" specular="0.20" shininess="0.30"/>
    <material name="mat_lipo" rgba="0.88 0.70 0.08 1" specular="0.25" shininess="0.40"/>
    <material name="mat_wire_red" rgba="0.82 0.12 0.10 1"/>
    <material name="mat_wire_blk" rgba="0.10 0.10 0.12 1"/>

    <mesh name="m_g12" file="drivetrain/gear_12t_m05.obj"/>
    <mesh name="m_g60" file="drivetrain/gear_60t_m05.obj"/>
    <mesh name="m_g10" file="drivetrain/gear_10t_m08.obj"/>
    <mesh name="m_g48" file="drivetrain/gear_48t_m08.obj"/>
    <mesh name="m_motor_stator" file="drivetrain/motor_stator_clean.obj"/>
    <mesh name="m_motor_bell" file="drivetrain/motor_bell_clean.obj"/>
    <mesh name="m_motor_shaft" file="drivetrain/motor_shaft_4mm.obj"/>
    <mesh name="m_crank" file="drivetrain/crank_arm_21mm.obj"/>
    <mesh name="m_conrod" file="drivetrain/conrod_65mm.obj"/>

    <mesh name="m_rocker_l" file="airframe/rocker_cuff_L.obj"/>
    <mesh name="m_rocker_r" file="airframe/rocker_cuff_R.obj"/>
    <mesh name="m_wing_in_l" file="airframe/wing_inner_L.obj"/>
    <mesh name="m_wing_in_r" file="airframe/wing_inner_R.obj"/>
    <mesh name="m_alula_l" file="airframe/alula_L.obj"/>
    <mesh name="m_alula_r" file="airframe/alula_R.obj"/>
    <mesh name="m_wing_out_l" file="airframe/wing_outer_L.obj"/>
    <mesh name="m_wing_out_r" file="airframe/wing_outer_R.obj"/>
    <mesh name="m_fuselage" file="airframe/fuselage_frame.obj"/>
    <mesh name="m_battery" file="airframe/battery_3s_pack.obj"/>
    <mesh name="m_tail_vane" file="airframe/tail_trim_vane.obj"/>
  </asset>

  <worldbody>
    <light pos="0.8 -0.9 1.6" dir="-0.45 0.50 -0.75" diffuse="0.95 0.95 0.95" castshadow="true"/>
    <geom name="floor" type="plane" size="5 5 0.1" pos="0 0 0" material="mat_floor"/>

    <!-- Lab Wind-Tunnel Vertical Heave & Pitch-Gimbal Stand (0.92m tall clear height so wings NEVER touch floor!) -->
    <body name="tunnel_post" pos="0 0 0">
      <geom name="stand_base" type="cylinder" size="0.20 0.008" pos="-0.160 0 0.008" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
      <geom name="stand_mast" type="cylinder" size="0.008 0.850" pos="-0.160 0 0.858" material="mat_alu" contype="0" conaffinity="0" group="1"/>

      <body name="gimbal_carriage" pos="-0.160 0 0.920">
        <!-- Damped Vertical Heave Joint (fluid air-cushion damping eliminates wild bouncing, zero floor reach!) -->
        <joint name="rig_heave_joint" type="slide" axis="0 0 1" range="-0.25 0.65" limited="true" damping="2.2"/>
        <inertial pos="0.128 0 -0.050" mass="0.005" diaginertia="0.00001 0.00001 0.00001"/>
        <geom name="heave_collar" type="cylinder" size="0.015 0.016" material="mat_ti" contype="0" conaffinity="0" group="1"/>
        <!-- Cantilever Twin-Fork Gimbal Arm reaching below keel & outboard of +/-21mm battery rail -->
        <geom name="sting_vert" type="box" size="0.006 0.006 0.055" pos="0 0 -0.055" material="mat_alu" contype="0" conaffinity="0" group="1"/>
        <geom name="sting_fwd" type="box" size="0.068 0.006 0.006" pos="0.064 0 -0.112" material="mat_alu" contype="0" conaffinity="0" group="1"/>
        <geom name="sting_cross" type="box" size="0.005 0.032 0.005" pos="0.128 0 -0.112" material="mat_alu" contype="0" conaffinity="0" group="1"/>
        <geom name="sting_fork_l" type="box" size="0.005 0.004 0.050" pos="0.128 +0.030 -0.062" material="mat_alu" contype="0" conaffinity="0" group="1"/>
        <geom name="sting_fork_r" type="box" size="0.005 0.004 0.050" pos="0.128 -0.030 -0.062" material="mat_alu" contype="0" conaffinity="0" group="1"/>
        <geom name="sting_piv_pin" type="cylinder" size="0.003 0.034" euler="1.5707963 0 0" pos="0.128 0 -0.0115" material="mat_steel" contype="0" conaffinity="0" group="1"/>

        <!-- Bird Pitch Gimbal at Aircraft CoM (X = -0.032 m in airframe frame -> world X = -0.032) -->
        <body name="airframe" pos="0.160 0 0">
          <!-- Gimbal centered at CoM offset (-0.032, 0, -0.0115) in airframe frame; gentle roll centering spring -->
          <joint name="rig_pitch_joint" type="hinge" axis="0 1 0" pos="-0.032 0 -0.0115" range="-0.60 0.60" limited="true" damping="0.18"/>
          <joint name="rig_roll_joint" type="hinge" axis="1 0 0" pos="-0.032 0 -0.0115" range="-0.35 0.35" limited="true" stiffness="3.2" damping="0.65"/>
          <!-- Main Chassis & Avionics Mass (0.444 kg so total flying bird + tail vane + 145g battery + wings = 0.950 kg exact!) -->
          <inertial pos="-0.032 0 -0.0115" mass="0.444" diaginertia="0.0160 0.0240 0.0350"/>
          <geom name="chassis_geom" class="mech_visual" mesh="m_fuselage" material="mat_carbon"/>

          <!-- ESC Power Pad Anchor Sites for Dynamic XT60 Battery Cables -->
          <site name="esc_pad_pos" pos="-0.004 +0.005 -0.022" size="0.002"/>
          <site name="esc_pad_neg" pos="-0.004 -0.005 -0.022" size="0.002"/>
          <site name="cable_loop_pos" pos="-0.026 +0.012 -0.070" size="0.002"/>
          <site name="cable_loop_neg" pos="-0.026 -0.012 -0.070" size="0.002"/>

          <!-- Physical Sliding 3S 1300mAh LiPo Battery (145 g, +X Forward = Nose-Down Pitch Trim, +/-14 mm rail!) -->
          <body name="battery_3s" pos="-0.072 0 -0.042">
            <joint name="battery_slide_joint" type="slide" axis="1 0 0" range="-0.014 0.014" limited="true" damping="2.0"/>
            <inertial pos="0 0 0" mass="0.145" diaginertia="0.00009 0.00009 0.00009"/>
            <geom name="lipo_geom" class="mech_visual" mesh="m_battery" material="mat_lipo"/>
            <site name="bat_xt60_pos" pos="+0.036 +0.006 0" size="0.002"/>
            <site name="bat_xt60_neg" pos="+0.036 -0.006 0" size="0.002"/>
          </body>

          <!-- Aft Pitch Trim Stabilizer Surface (+q_tail = trailing edge UP = nose-UP trim moment) -->
          <body name="tail_trim_vane" pos="-0.290 0 -0.008">
            <joint name="tail_pitch_joint" type="hinge" axis="0 -1 0" range="-0.44 0.44" limited="true" damping="0.08"/>
            <inertial pos="-0.06 0 0" mass="0.012" diaginertia="0.00003 0.00003 0.00006"/>
            <geom name="tail_vane_geom" class="mech_visual" mesh="m_tail_vane" material="mat_wing_brown"/>
          </body>

{chr(10).join(bays)}
        </body>
      </body>
    </body>
  </worldbody>

  <tendon>
    <spatial name="xt60_red_lead" width="0.0018" material="mat_wire_red">
      <site site="bat_xt60_pos"/>
      <site site="cable_loop_pos"/>
      <site site="esc_pad_pos"/>
    </spatial>
    <spatial name="xt60_blk_lead" width="0.0018" material="mat_wire_blk">
      <site site="bat_xt60_neg"/>
      <site site="cable_loop_neg"/>
      <site site="esc_pad_neg"/>
    </spatial>
  </tendon>

    <equality>
    <joint name="eq_s1_l" joint1="layshaft_l_joint" joint2="motor_l_joint" polycoef="0 -0.2000000000000000 0 0 0"/>
    <joint name="eq_s2_l" joint1="crank_l_joint" joint2="layshaft_l_joint" polycoef="0 -0.20833333333333334 0 0 0"/>
    <joint name="eq_s1_r" joint1="layshaft_r_joint" joint2="motor_r_joint" polycoef="0 -0.2000000000000000 0 0 0"/>
    <joint name="eq_s2_r" joint1="crank_r_joint" joint2="layshaft_r_joint" polycoef="0 -0.20833333333333334 0 0 0"/>
    <connect name="eq_pin_b_l" body1="conrod_l" body2="rocker_l" anchor="0 0 0.065000"/>
    <connect name="eq_pin_b_r" body1="conrod_r" body2="rocker_r" anchor="0 0 0.065000"/>
    <!-- Symmetric L/R Morphing Coupling (single UI slider drives both Left & Right seamlessly!) -->
    <joint name="eq_fold_sym" joint1="wrist_fold_r_joint" joint2="wrist_fold_l_joint" polycoef="0 1 0 0 0"/>
    <joint name="eq_alula_sym" joint1="alula_r_joint" joint2="alula_l_joint" polycoef="0 1 0 0 0"/>
  </equality>

  <!-- Native MuJoCo Control Sliders (0-4 read by Python; 5-9 real servo position actuators!) -->
  <actuator>
    <general name="Throttle (0..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>
    <general name="Airspeed_mps (0..14)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 14"/>
    <general name="Roll_Diff (-0.3..0.3)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="-0.30 0.30"/>
    <general name="Feather_Splay (0..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>
    <general name="SlowMo (0.05..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0.05 1.0"/>

    <position name="Battery_CG_m (-14..+14mm)" joint="battery_slide_joint" kp="1600" kv="32" ctrllimited="true" ctrlrange="-0.014 0.014"/>
    <position name="Wrist_Fold (0..0.48rad)" joint="wrist_fold_l_joint" kp="12.0" kv="0.8" ctrllimited="true" ctrlrange="0 0.48"/>
    <position name="Root_Twist_L (-0.2..0.2)" joint="twist_l_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.20 0.20"/>
    <position name="Root_Twist_R (-0.2..0.2)" joint="twist_r_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.20 0.20"/>
    <position name="Alula_Slot (0..0.44rad)" joint="alula_l_joint" kp="3.5" kv="0.25" ctrllimited="true" ctrlrange="0 0.44"/>
    <position name="Tail_Trim (-0.44..+0.44)" joint="tail_pitch_joint" kp="4.5" kv="0.30" ctrllimited="true" ctrlrange="-0.44 0.44"/>
  </actuator>
</mujoco>
"""
    out_path.write_text(xml, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    meshes = build_all_airframe_meshes()
    for name, p in meshes.items():
        print(f"Generated M2 mesh: {name} ({p.stat().st_size} bytes)")
    mjcf = write_airframe_windtunnel_mjcf()
    print(f"Generated M2 MJCF: {mjcf}")
