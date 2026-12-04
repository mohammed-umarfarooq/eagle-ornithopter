"""
Stage 1 Parametric CAD & MJCF Builder: Standalone Multi-Piece Foldable Feathered Wing Test Bench.
Generates watertight .obj meshes in MuJoCo coordinates (+X Fwd, +Y Left, +Z Up) inside
`aquila_sim_v2/assembly/meshes/fold_wing/` and writes `stage1_folding_wings_bench.xml`.

Includes:
- Dual Sunnysky X2830-1000KV motors + 24:1 compound involute spur gears + 65 mm 4-bar linkages
  (reusing verified M1 drivetrain CAD) mounted on a clean tall lab test pedestal (Z = 0.52 m).
- Active Root Twist + 3-segment PigeonBot/Eagle Z-Fold Arm per side:
    Humerus (195 mm, shoulder_sweep 0 -> +82 deg)
    Forearm (180 mm, elbow_fold 0 -> +160 deg forward tuck)
    Hand    (115 mm, wrist_fold 0 -> +166 deg backward Z-fold)
- 9 individually pivoted, Z-staggered (1.4 mm layer spacing -> zero clipping) feather blades per wing:
    Secondaries S1..S4 on Forearm, Slotted Primaries P6..P10 on Hand.
- Visible Shoulder Wing-Fold Rotary Servo + Brass Sector Horn + Active Alula Slot +
  3 Titanium Pushrod Linkages + 2 Cream Dyneema Feather Fan Tendons so every folding actuator is visible.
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
from .build_m2_airframe_cad import _camber_airfoil_section, _loft_wing_sections

FOLD_MESH_DIR = ASSEMBLY_DIR / "meshes" / "fold_wing"

# Anatomically graduated overlapping feather specifications (pivot x, pivot y_abs, z_layer, length, max_chord, open_deg, fold_deg, is_slotted)
TERTIAL_SPECS = [
    # Humerus = 0.195 m; broad 76 mm overlapped paddle feathers (spacing 46 mm -> >40% solid shingle overlap, ZERO gaps!)
    ("t1", -0.010, 0.024, -0.00840, 0.148, 0.076, -2.0, -80.0, False),
    ("t2", -0.010, 0.070, -0.00715, 0.151, 0.076, -4.0, -81.5, False),
    ("t3", -0.010, 0.116, -0.00590, 0.154, 0.074, -6.0, -83.0, False),
    ("t4", -0.010, 0.162, -0.00465, 0.157, 0.072, -8.0, -84.5, False),
]

SECONDARY_SPECS = [
    # Forearm = 0.180 m; S1 (y_global=0.210) overlaps T4 (y_global=0.267-0.105 -> 0.162) right across the elbow joint!
    ("s1", -0.010, 0.015, -0.00340, 0.160, 0.070, -10.0, +78.0, False),
    ("s2", -0.010, 0.052, -0.00215, 0.164, 0.070, -12.0, +79.5, False),
    ("s3", -0.009, 0.089, -0.00090, 0.168, 0.068, -15.0, +81.0, False),
    ("s4", -0.008, 0.126, +0.00035, 0.172, 0.066, -18.0, +82.0, False),
    ("s5", -0.008, 0.163, +0.00160, 0.174, 0.064, -22.0, +83.0, False),
]

PRIMARY_SPECS = [
    # Hand = 0.115 m; P5 seals the wrist seam; P6-P10 overlap tightly 0..72% span, slotted fingers ONLY at outer 28%!
    ("p5", -0.009, 0.010, +0.00285, 0.176, 0.060, -27.0, -85.0, False),
    ("p6", -0.008, 0.029, +0.00410, 0.182, 0.056, -35.0, -86.5, True),
    ("p7", -0.007, 0.048, +0.00535, 0.188, 0.052, -46.0, -88.0, True),
    ("p8", -0.006, 0.067, +0.00660, 0.194, 0.048, -59.0, -90.0, True),
    ("p9", -0.004, 0.085, +0.00785, 0.185, 0.044, -72.0, -92.0, True),
    ("p10", -0.003, 0.102, +0.00910, 0.169, 0.039, -84.0, -94.0, True),
]

SH_SWEEP_MAX_RAD = math.radians(82.0)   # Humerus aft sweep
EL_FOLD_MAX_RAD = math.radians(160.0)   # Forearm forward fold relative to humerus (-78 deg world net)
WR_FOLD_MAX_RAD = math.radians(166.0)   # Hand backward Z-fold relative to forearm (+88 deg world net)


def _cylinder_z(
    x: float,
    y: float,
    z0: float,
    z1: float,
    r: float,
    segs: int = 20,
    verts: list | None = None,
    faces: list | None = None,
) -> tuple[list, list]:
    v = verts if verts is not None else []
    f = faces if faces is not None else []
    base = len(v)
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        v.append((px, py, z0))
        v.append((px, py, z1))
    c0 = len(v)
    v.append((x, y, z0))
    c1 = len(v)
    v.append((x, y, z1))
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1 = base + 2 * i, base + 2 * i + 1
        b0, b1 = base + 2 * j, base + 2 * j + 1
        f.append((a0, b0, b1, a1))
        f.append((c0, a0, b0))
        f.append((c1, b1, a1))
    return v, f


def _build_feather_blade_obj(
    path: Path,
    y_sign: float,
    length: float,
    chord_max: float,
    slotted_tip: bool = False,
) -> None:
    """
    Build an asymmetric eagle flight feather along local -X from root pivot (0, 0, 0) to tip (-length).
    Full-width overlapping paddle vane across 0..84% length eliminates air leakage so wing generates clean lift/thrust;
    outermost 28% on outer primaries emarginates smoothly into iconic eagle wingtip slots.
    """
    v: list[tuple[float, float, float]] = []
    f: list[tuple[int, ...]] = []

    # Pivot hub + visible brass-colored linkage horn at upper origin
    _cylinder_z(0.0, 0.0, -0.0012, +0.0026, 0.0042, segs=14, verts=v, faces=f)
    _box(-0.002, +0.007, -y_sign * 0.009 - 0.002, -y_sign * 0.009 + 0.002, +0.0005, +0.0045, v, f)

    # Central stiffened quill (rachis) spine from x=+0.005 to x=-0.94*length
    n_spine = 8
    r0_pts = []
    for k in range(n_spine + 1):
        t = k / n_spine
        xk = 0.005 - t * (0.95 * length)
        zk = 0.0009 * (1.0 - 0.65 * t)
        hw = 0.0019 * (1.0 - 0.72 * t) + 0.0003
        ht = 0.0006 * (1.0 - 0.55 * t) + 0.0002
        base = len(v)
        v.extend([
            (xk, -hw, zk - ht),
            (xk, +hw, zk - ht),
            (xk, +hw, zk + ht),
            (xk, -hw, zk + ht),
        ])
        r0_pts.append(base)
    for k in range(n_spine):
        a, b = r0_pts[k], r0_pts[k + 1]
        f.extend([
            (a + 0, a + 1, b + 1, b + 0),
            (a + 1, a + 2, b + 2, b + 1),
            (a + 2, a + 3, b + 3, b + 2),
            (a + 3, a + 0, b + 0, b + 3),
        ])

    # Broad overlapping paddle vane (stays >=94% wide out to 82% length -> ZERO gaps along trailing edge!)
    n_span = 12
    rings: list[int] = []
    for k in range(n_span + 1):
        t = k / n_span
        xk = 0.002 - t * (length + 0.002)
        if not slotted_tip:
            # Tertials, secondaries & inner P5: full-width squared paddle rounding cleanly only in last 16%
            if t < 0.84:
                env = 0.94 + 0.06 * math.sin(math.pi * min(1.0, t / 0.84))
            else:
                u_tip = (t - 0.84) / 0.16
                env = 0.94 * (max(0.0, 1.0 - u_tip * u_tip) ** 0.45)
                env = max(0.28, env)
            w_lead = 0.36 * chord_max * env
            w_trail = 0.64 * chord_max * env
        else:
            # Outer slotted primaries P6-P10: airtight overlapping web on basal 70%, narrow finger slot ONLY on outer 30%
            if t < 0.70:
                env = 0.92 + 0.08 * math.sin(math.pi * min(1.0, t / 0.70))
                w_lead = 0.36 * chord_max * env
                w_trail = 0.64 * chord_max * env
            else:
                u_tip = (t - 0.70) / 0.30
                taper = max(0.18, (max(0.0, 1.0 - u_tip * u_tip) ** 0.50))
                # Emargination steps outer primary web down cleanly so finger slots open at tip only
                w_lead = 0.24 * chord_max * taper
                w_trail = 0.38 * chord_max * taper

        if y_sign > 0:
            y_out, y_in = +w_lead, -w_trail
        else:
            y_out, y_in = -w_lead, +w_trail
        y_mid = 0.5 * (y_out + y_in)
        z_arch = 0.0008 * (1.0 - 0.55 * t)
        ht = 0.00045 * (1.0 - 0.30 * t)

        # 6-point thin airfoil camber ring across vane width
        pts_yz = [
            (y_in, -ht * 0.5),
            (y_mid, z_arch - ht * 0.5),
            (y_out, -ht * 0.5),
            (y_out, +ht * 0.5),
            (y_mid, z_arch + ht * 0.5),
            (y_in, +ht * 0.5),
        ]
        base = len(v)
        for py, pz in pts_yz:
            v.append((xk, py, pz))
        rings.append(base)

    for k in range(n_span):
        a, b = rings[k], rings[k + 1]
        for j in range(6):
            jn = (j + 1) % 6
            f.append((a + j, a + jn, b + jn, b + j))
    # Cap root & tip cleanly
    a0, ae = rings[0], rings[-1]
    f.append((a0 + 0, a0 + 5, a0 + 4, a0 + 3, a0 + 2, a0 + 1))
    f.append((ae + 0, ae + 1, ae + 2, ae + 3, ae + 4, ae + 5))

    _write_obj(path, v, f)


def build_all_stage1_wing_meshes() -> dict[str, Path]:
    """Generate M1 drivetrain + all Stage 1 segmented folding wing & feather CAD meshes."""
    out: dict[str, Path] = {}
    out.update(build_all_drivetrain_meshes())

    # 1. Clean Test Rig Torso Spar & Pedestal Base Mount (sits centered at X=0, Y=0, Z=0 in rig head frame)
    v_ped, f_ped = [], []
    # Main upper carbon keel bar supporting M1 gearboxes & nose/tail stubs
    _box(-0.240, +0.160, -0.018, +0.018, -0.018, -0.004, v_ped, f_ped)
    # Tapered aerodynamic nose cone pointer (+X forward indicator)
    _cylinder_yz(+0.100, +0.195, 0.016, 0.0, -0.012, 18, v_ped, f_ped)
    _box(+0.195, +0.235, -0.005, +0.005, -0.016, -0.007, v_ped, f_ped)
    # Gearbox bottom bridge & structural side cheeks
    for sy in (-1.0, +1.0):
        _box(-0.220, +0.080, sy * 0.028 - 0.0025, sy * 0.028 + 0.0025, -0.092, -0.086, v_ped, f_ped)
    _box(-0.028, +0.036, -0.036, +0.036, -0.094, -0.084, v_ped, f_ped)
    p_ped = FOLD_MESH_DIR / "wing_bench_chassis.obj"
    _write_obj(p_ped, v_ped, f_ped)
    out[p_ped.name] = p_ped

    # 2. Visible Shoulder Wing-Fold Rotary Servo Housing + Brass Sector Horn
    v_srv, f_srv = [], []
    _cylinder_z(0.0, 0.0, -0.011, +0.011, 0.0115, 22, v_srv, f_srv)
    _box(-0.016, +0.016, -0.011, +0.011, -0.011, +0.007, v_srv, f_srv)
    p_srv = FOLD_MESH_DIR / "fold_servo_body.obj"
    _write_obj(p_srv, v_srv, f_srv)
    out[p_srv.name] = p_srv

    v_hrn, f_hrn = [], []
    _cylinder_z(0.0, 0.0, -0.0025, +0.0030, 0.0065, 18, v_hrn, f_hrn)
    _box(-0.004, +0.034, -0.004, +0.004, -0.0020, +0.0020, v_hrn, f_hrn)
    _cylinder_z(+0.031, 0.0, -0.0030, +0.0030, 0.0035, 14, v_hrn, f_hrn)
    p_hrn = FOLD_MESH_DIR / "fold_servo_horn.obj"
    _write_obj(p_hrn, v_hrn, f_hrn)
    out[p_hrn.name] = p_hrn

    # 3. Left & Right Articulated Wing Segments (Rocker Cuff + Root Shell + Humerus + Forearm + Hand + Alula + 9 Feathers)
    for side, s in [("L", +1.0), ("R", -1.0)]:
        # Rocker cuff (connects O4 shoulder pin at Y=0 to conrod pin B at Y=-s*39.916mm, Z=-20.779mm + arm hub Y=+s*25mm)
        v_rk, f_rk = [], []
        _bar_between_yz(0.0, 0.006, 0.0, 0.0, -s * 0.039916, -0.020779, 0.009, v_rk, f_rk)
        _bar_between_yz(0.0, 0.007, 0.0, 0.0, s * 0.025, 0.0, 0.010, v_rk, f_rk)
        _cylinder_yz(-0.006, +0.006, 0.0065, s * 0.025, 0.0, 18, v_rk, f_rk)
        p_rk = FOLD_MESH_DIR / f"rocker_cuff_{side}.obj"
        _write_obj(p_rk, v_rk, f_rk)
        out[p_rk.name] = p_rk

        # Root shoulder bridge (0 -> +0.030m in arm Y) + fixed pushrod idler post
        v_rt, f_rt = [], []
        _box(-0.022, +0.034, 0.0, s * 0.032, -0.006, +0.006, v_rt, f_rt)
        _cylinder_z(0.0, s * 0.030, -0.0065, +0.0065, 0.0075, 16, v_rt, f_rt)
        _cylinder_z(+0.018, s * 0.018, +0.004, +0.014, 0.0032, 12, v_rt, f_rt)
        p_rt = FOLD_MESH_DIR / f"wing_root_hub_{side}.obj"
        _write_obj(p_rt, v_rt, f_rt)
        out[p_rt.name] = p_rt

        # Humerus Leading-Edge Spar & Covert Fairing (0 -> 0.195 m, sleek 70 mm spar so T1-T3 tertials form wing panel!)
        sec_hum = [
            (0.000, +0.040, +0.002, 0.070, 0.06),
            (0.095, +0.042, +0.003, 0.072, 0.05),
            (0.195, +0.038, +0.002, 0.068, 0.03),
        ]
        v_hum, f_hum = _loft_wing_sections(sec_hum, s)
        _cylinder_z(0.0, s * 0.195, -0.006, +0.007, 0.0072, 16, v_hum, f_hum)
        _box(+0.024, +0.040, s * 0.015, s * 0.190, -0.0035, +0.0045, v_hum, f_hum)
        # Mechanical pushrod pins on humerus top surface
        _cylinder_z(+0.030, s * 0.055, +0.003, +0.015, 0.0035, 12, v_hum, f_hum)
        _cylinder_z(+0.022, s * 0.175, +0.003, +0.014, 0.0032, 12, v_hum, f_hum)
        p_hum = FOLD_MESH_DIR / f"wing_humerus_{side}.obj"
        _write_obj(p_hum, v_hum, f_hum)
        out[p_hum.name] = p_hum

        # Forearm Leading-Edge Spar & Covert Ridge (0 -> 0.180 m; exposes T3-S1-S4 seamlessly)
        sec_for = [
            (0.000, +0.037, +0.002, 0.064, 0.03),
            (0.090, +0.034, +0.002, 0.060, 0.02),
            (0.180, +0.030, +0.001, 0.054, 0.01),
        ]
        v_for, f_for = _loft_wing_sections(sec_for, s)
        _cylinder_z(0.0, 0.0, -0.005, +0.006, 0.0068, 16, v_for, f_for)
        _cylinder_z(0.0, s * 0.180, -0.005, +0.006, 0.0062, 16, v_for, f_for)
        _cylinder_z(+0.020, s * 0.028, +0.003, +0.013, 0.0035, 12, v_for, f_for)
        p_for = FOLD_MESH_DIR / f"wing_forearm_{side}.obj"
        _write_obj(p_for, v_for, f_for)
        out[p_for.name] = p_for

        # Sleek Compact Alula Thumb Featherlet (sweeps cleanly aft along forearm wrist edge even when folded)
        sec_alu = [
            (0.000, +0.010, +0.004, 0.028, 0.08),
            (0.030, -0.012, +0.005, 0.022, 0.06),
            (0.062, -0.036, +0.004, 0.011, 0.04),
        ]
        v_alu, f_alu = _loft_wing_sections(sec_alu, s)
        p_alu = FOLD_MESH_DIR / f"alula_{side}.obj"
        _write_obj(p_alu, v_alu, f_alu)
        out[p_alu.name] = p_alu

        # Hand / Carpometacarpus Leading Spar (0 -> 0.115 m; anchors fanned slotted P6-P10 primaries)
        sec_hnd = [
            (0.000, +0.028, +0.002, 0.048, 0.01),
            (0.060, +0.020, +0.002, 0.038, 0.00),
            (0.115, +0.008, +0.002, 0.022, -0.01),
        ]
        v_hnd, f_hnd = _loft_wing_sections(sec_hnd, s)
        _cylinder_z(0.0, 0.0, -0.005, +0.006, 0.0058, 16, v_hnd, f_hnd)
        _cylinder_z(+0.016, s * 0.022, +0.003, +0.012, 0.0032, 12, v_hnd, f_hnd)
        p_hnd = FOLD_MESH_DIR / f"wing_hand_{side}.obj"
        _write_obj(p_hnd, v_hnd, f_hnd)
        out[p_hnd.name] = p_hnd

        # Individual Articulated Feathers (T1-T4 Humerus Tertials + S1-S5 Secondaries + P5-P10 Primaries)
        for name, _, _, _, length, chord, _, _, is_slotted in TERTIAL_SPECS + SECONDARY_SPECS + PRIMARY_SPECS:
            p_feath = FOLD_MESH_DIR / f"feather_{name}_{side}.obj"
            _build_feather_blade_obj(p_feath, s, length=length, chord_max=chord, slotted_tip=is_slotted)
            out[p_feath.name] = p_feath

    return out


def write_stage1_wing_bench_mjcf(mjcf_out: Path | None = None) -> Path:
    """
    Generate modular MJCF `stage1_folding_wings_bench.xml` with:
    - Fixed tall carbon pedestal stand (Z = 0.52 m clear height)
    - Dual X2830 motors + 24:1 spur gears + 65 mm 4-bar linkages driving left/right rockers
    - Synchronized 3-segment Z-fold arms + Z-staggered S1-S4 and P6-P10 feather blades
    - Visible servo cylinder, rotating brass horn, titanium linkage pushrods, and Dyneema fan tendons.
    """
    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "stage1_folding_wings_bench.xml")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bays: list[str] = []
    eq_rows: list[str] = []
    tendon_rows: list[str] = []
    mesh_assets: list[str] = []

    for side, s, x_s1, x_s2, x_crk in [
        ("l", +1.0, +0.0275, +0.0205, +0.0120),
        ("r", -1.0, +0.0025, -0.0045, -0.0120),
    ]:
        su = side.upper()
        mesh_assets.extend([
            f'    <mesh name="m_rocker_{side}" file="fold_wing/rocker_cuff_{su}.obj"/>',
            f'    <mesh name="m_root_{side}" file="fold_wing/wing_root_hub_{su}.obj"/>',
            f'    <mesh name="m_humerus_{side}" file="fold_wing/wing_humerus_{su}.obj"/>',
            f'    <mesh name="m_forearm_{side}" file="fold_wing/wing_forearm_{su}.obj"/>',
            f'    <mesh name="m_alula_{side}" file="fold_wing/alula_{su}.obj"/>',
            f'    <mesh name="m_hand_{side}" file="fold_wing/wing_hand_{su}.obj"/>',
        ])
        for fname, *_ in TERTIAL_SPECS + SECONDARY_SPECS + PRIMARY_SPECS:
            mesh_assets.append(f'    <mesh name="m_{fname}_{side}" file="fold_wing/feather_{fname}_{su}.obj"/>')

        ym, zm = s * 0.028000, -0.0288574
        yl, zl = s * 0.016500, -0.0427048
        yc, zc = s * 0.010084, -0.0650000
        ys, zs = s * 0.050000, 0.0000000

        phi1 = math.atan2(zl - zm, yl - ym)
        q12_0, q60_0 = phi1, phi1 + math.pi + math.pi / 60.0
        phi2 = math.atan2(zc - zl, yc - yl)
        q10_0, q48_0 = phi2, phi2 + math.pi + math.pi / 48.0

        ax_flap = "1 0 0" if side == "l" else "-1 0 0"
        ax_twist = f"0 {s:.0f} 0"
        ax_aft = f"0 0 {s:.0f}"      # +angle sweeps (+s*Y) vector AFT toward (-X)
        ax_fwd = f"0 0 {-s:.0f}"     # +angle bends (+s*Y) vector FWD toward (+X)
        dx_s2_crk = x_s2 - x_crk
        dx_s1_s2 = x_s1 - x_s2
        x_fw = x_s1 + 0.0055
        y_fw_mid = s * 0.0300
        x_sh_col = +0.0040 if side == "l" else -0.0200
        x_wing_off = -0.0120 if side == "l" else +0.0120  # Aligns both L/R wings at symmetric X=0!

        def _bridge(x0: float, x1: float, py: float, pz: float, rad: float) -> str:
            cx = 0.5 * (x0 + x1)
            hl = max(0.0015, 0.5 * abs(x1 - x0))
            return f'type="cylinder" size="{rad:.4f} {hl:.4f}" euler="0 1.5707963 0" pos="{cx:.6f} {py:.6f} {pz:.6f}" contype="0" conaffinity="0" group="1"'

        # Inner Humerus Tertial feathers T1..T4 + Fan Cable Sites (invisible tip tracking sites in group 3)
        tert_xml = []
        tert_sites = [f'      <site site="cable_humerus_anchor_{side}"/>']
        for fname, fx, fy_abs, fz, flen, _, deg_open, deg_fold, _ in TERTIAL_SPECS:
            eul_z = s * math.radians(deg_open)
            slope = math.radians(deg_fold - deg_open) / SH_SWEEP_MAX_RAD
            tert_xml.append(f"""            <body name="feather_{fname}_{side}" pos="{fx:.4f} {s * fy_abs:.4f} {fz:.4f}" euler="0 0 {eul_z:.6f}">
              <joint name="{fname}_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.00018" damping="0.0008"/>
              <inertial pos="{-0.45 * flen:.4f} 0 0" mass="0.0018" diaginertia="2e-6 6e-6 8e-6"/>
              <geom name="{fname}_geom_{side}" class="mech_visual" mesh="m_{fname}_{side}" material="mat_wing_brown"/>
              <site name="site_{fname}_horn_{side}" pos="+0.003 {-s * 0.008:.4f} +0.0095" size="0.0016" material="mat_brass"/>
              <site name="site_{fname}_tip_{side}" pos="{-flen:.4f} 0 0" size="0.0010" rgba="0 0 0 0" group="3"/>
            </body>""")
            tert_sites.append(f'      <site site="site_{fname}_horn_{side}"/>')
            eq_rows.append(
                f'    <joint name="eq_feath_{fname}_{side}" joint1="{fname}_{side}_joint" '
                f'joint2="shoulder_sweep_l_joint" polycoef="0 {slope:.6f} 0 0 0" solref="0.004 1"/>'
            )

        # Secondary feather XML blocks (mounted on forearm) + Fan Cable Sites
        sec_xml = []
        sec_sites = [f'      <site site="cable_elbow_anchor_{side}"/>']
        for fname, fx, fy_abs, fz, flen, _, deg_open, deg_fold, _ in SECONDARY_SPECS:
            eul_z = s * math.radians(deg_open)
            slope = math.radians(deg_fold - deg_open) / SH_SWEEP_MAX_RAD
            sec_xml.append(f"""              <body name="feather_{fname}_{side}" pos="{fx:.4f} {s * fy_abs:.4f} {fz:.4f}" euler="0 0 {eul_z:.6f}">
                <joint name="{fname}_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.00018" damping="0.0008"/>
                <inertial pos="{-0.45 * flen:.4f} 0 0" mass="0.0016" diaginertia="2e-6 6e-6 8e-6"/>
                <geom name="{fname}_geom_{side}" class="mech_visual" mesh="m_{fname}_{side}" material="mat_wing_brown"/>
                <site name="site_{fname}_horn_{side}" pos="+0.003 {-s * 0.008:.4f} +0.0095" size="0.0016" material="mat_brass"/>
                <site name="site_{fname}_tip_{side}" pos="{-flen:.4f} 0 0" size="0.0010" rgba="0 0 0 0" group="3"/>
              </body>""")
            sec_sites.append(f'      <site site="site_{fname}_horn_{side}"/>')
            eq_rows.append(
                f'    <joint name="eq_feath_{fname}_{side}" joint1="{fname}_{side}_joint" '
                f'joint2="shoulder_sweep_l_joint" polycoef="0 {slope:.6f} 0 0 0" solref="0.004 1"/>'
            )

        # Primary feather XML blocks (mounted on hand) + Fan Cable Sites
        prim_xml = []
        prim_sites = [f'      <site site="cable_wrist_anchor_{side}"/>']
        for fname, fx, fy_abs, fz, flen, _, deg_open, deg_fold, _ in PRIMARY_SPECS:
            eul_z = s * math.radians(deg_open)
            slope = math.radians(deg_fold - deg_open) / SH_SWEEP_MAX_RAD
            prim_xml.append(f"""                <body name="feather_{fname}_{side}" pos="{fx:.4f} {s * fy_abs:.4f} {fz:.4f}" euler="0 0 {eul_z:.6f}">
                  <joint name="{fname}_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.00018" damping="0.0008"/>
                  <inertial pos="{-0.45 * flen:.4f} 0 0" mass="0.0014" diaginertia="2e-6 6e-6 8e-6"/>
                  <geom name="{fname}_geom_{side}" class="mech_visual" mesh="m_{fname}_{side}" material="mat_wing_tip"/>
                  <site name="site_{fname}_horn_{side}" pos="+0.003 {-s * 0.008:.4f} +0.0095" size="0.0016" material="mat_brass"/>
                  <site name="site_{fname}_tip_{side}" pos="{-flen:.4f} 0 0" size="0.0010" rgba="0 0 0 0" group="3"/>
                </body>""")
            prim_sites.append(f'      <site site="site_{fname}_horn_{side}"/>')
            eq_rows.append(
                f'    <joint name="eq_feath_{fname}_{side}" joint1="{fname}_{side}_joint" '
                f'joint2="shoulder_sweep_l_joint" polycoef="0 {slope:.6f} 0 0 0" solref="0.004 1"/>'
            )

        # Arm structural gear ratios relative to master shoulder_sweep_l_joint
        el_slope = EL_FOLD_MAX_RAD / SH_SWEEP_MAX_RAD
        wr_slope = WR_FOLD_MAX_RAD / SH_SWEEP_MAX_RAD
        horn_slope = math.radians(140.0) / SH_SWEEP_MAX_RAD
        if side == "r":
            eq_rows.append(
                '    <joint name="eq_sh_sweep_r" joint1="shoulder_sweep_r_joint" '
                'joint2="shoulder_sweep_l_joint" polycoef="0 1.000000 0 0 0" solref="0.004 1"/>'
            )
            eq_rows.append(
                '    <joint name="eq_alula_sym" joint1="alula_r_joint" '
                'joint2="alula_l_joint" polycoef="0 1.000000 0 0 0" solref="0.004 1"/>'
            )
        eq_rows.extend([
            f'    <joint name="eq_elbow_{side}" joint1="elbow_fold_{side}_joint" joint2="shoulder_sweep_l_joint" polycoef="0 {el_slope:.6f} 0 0 0" solref="0.004 1"/>',
            f'    <joint name="eq_wrist_{side}" joint1="wrist_fold_{side}_joint" joint2="shoulder_sweep_l_joint" polycoef="0 {wr_slope:.6f} 0 0 0" solref="0.004 1"/>',
            f'    <joint name="eq_servo_horn_{side}" joint1="fold_horn_{side}_joint" joint2="shoulder_sweep_l_joint" polycoef="0 {horn_slope:.6f} 0 0 0" solref="0.004 1"/>',
        ])

        # Visible metallic titanium linkage pushrods + cream Dyneema feather fan cables
        tendon_rows.extend([
            f"""    <spatial name="rod_humerus_{side}" width="0.0022" material="mat_ti">
      <site site="site_horn_tip_{side}"/>
      <site site="site_hum_clevis_{side}"/>
    </spatial>""",
            f"""    <spatial name="rod_elbow_{side}" width="0.0020" material="mat_ti">
      <site site="site_root_idler_{side}"/>
      <site site="site_for_bellcrank_{side}"/>
    </spatial>""",
            f"""    <spatial name="rod_wrist_{side}" width="0.0018" material="mat_ti">
      <site site="site_hum_elbow_idler_{side}"/>
      <site site="site_hnd_bellcrank_{side}"/>
    </spatial>""",
            f"""    <spatial name="dyneema_tert_fan_{side}" width="0.0012" material="mat_dyneema">
{chr(10).join(tert_sites)}
    </spatial>""",
            f"""    <spatial name="dyneema_sec_fan_{side}" width="0.0012" material="mat_dyneema">
{chr(10).join(sec_sites)}
    </spatial>""",
            f"""    <spatial name="dyneema_prim_fan_{side}" width="0.0012" material="mat_dyneema">
{chr(10).join(prim_sites)}
    </spatial>""",
        ])

        bays.append(f"""      <!-- ==================== {su} 24:1 POWERTRAIN + Z-FOLD FEATHERED WING ==================== -->
      <geom name="firewall_{side}" type="box" size="0.0015 0.0220 0.0365" pos="{x_fw:.6f} {y_fw_mid:.6f} -0.0595" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
      <geom name="mount_flange_{side}" type="cylinder" size="0.0145 0.0020" euler="0 1.5707963 0" pos="{x_fw:.6f} {ym:.6f} {zm:.6f}" material="mat_alu" contype="0" conaffinity="0" group="1"/>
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

      <body name="rocker_{side}" pos="{x_crk:.6f} {ys:.6f} {zs:.6f}">
        <joint name="rocker_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0 {s * 0.020:.3f} -0.005" mass="0.015" diaginertia="0.00002 0.00001 0.00002"/>
        <geom name="rocker_cuff_{side}" class="mech_visual" mesh="m_rocker_{side}" material="mat_alu"/>

        <!-- Root Hub with Active Root Twist Servo + Visible Wing-Fold Servo & Brass Horn -->
        <body name="wing_root_{side}" pos="{x_wing_off:.4f} {s * 0.025:.4f} 0" euler="{s * 0.4799655:.6f} 0 0">
          <joint name="twist_{side}_joint" type="hinge" axis="{ax_twist}" range="-0.22 0.22" limited="true" armature="0.0005" damping="0.04"/>
          <inertial pos="0 {s * 0.015:.3f} 0" mass="0.012" diaginertia="1e-5 1e-5 1e-5"/>
          <geom name="wing_root_geom_{side}" class="mech_visual" mesh="m_root_{side}" material="mat_carbon"/>
          <geom name="fold_servo_{side}" class="mech_visual" mesh="m_fold_servo" pos="0.012 {s * 0.006:.4f} 0.015" material="mat_alu"/>
          <site name="site_root_idler_{side}" pos="+0.018 {s * 0.018:.4f} +0.014" size="0.0022" material="mat_ti"/>

          <body name="fold_servo_horn_{side}" pos="0.012 {s * 0.006:.4f} 0.028" euler="0 0 {-0.65 if side == 'l' else +0.65:.3f}">
            <joint name="fold_horn_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.0002" damping="0.002"/>
            <inertial pos="0.015 0 0" mass="0.003" diaginertia="2e-6 2e-6 2e-6"/>
            <geom name="fold_horn_geom_{side}" class="mech_visual" mesh="m_servo_horn" material="mat_brass"/>
            <site name="site_horn_tip_{side}" pos="0.031 0 0" size="0.0022" material="mat_brass"/>
          </body>

          <!-- SEGMENT 1: Humerus (0 -> 195 mm, sweeps backward 0 -> +82 deg) -->
          <body name="wing_humerus_{side}" pos="0 {s * 0.030:.4f} +0.001">
            <joint name="shoulder_sweep_{side}_joint" type="hinge" axis="{ax_aft}" range="0 {SH_SWEEP_MAX_RAD:.6f}" limited="true" armature="0.0012" damping="0.012"/>
            <inertial pos="-0.01 {s * 0.095:.3f} 0" mass="0.025" diaginertia="0.00016 0.00003 0.00018"/>
            <geom name="wing_hum_geom_{side}" class="mech_visual" mesh="m_humerus_{side}" material="mat_wing_brown"/>
            <site name="site_hum_clevis_{side}" pos="+0.030 {s * 0.055:.4f} +0.014" size="0.0020" material="mat_ti"/>
            <site name="site_hum_elbow_idler_{side}" pos="+0.022 {s * 0.175:.4f} +0.013" size="0.0020" material="mat_ti"/>
            <site name="cable_humerus_anchor_{side}" pos="-0.008 {s * 0.012:.4f} +0.008" size="0.0018" material="mat_brass"/>
            <site name="site_elbow_{side}" pos="0 {s * 0.195:.4f} 0" size="0.0010" rgba="0 0 0 0" group="3"/>

            <!-- Inner Humerus Tertial/Covert Feathers T1..T3 -->
{chr(10).join(tert_xml)}

            <!-- SEGMENT 2: Forearm (0 -> 180 mm, folds forward 0 -> +160 deg relative to humerus!) -->
            <body name="wing_forearm_{side}" pos="0 {s * 0.195:.4f} +0.0030">
              <joint name="elbow_fold_{side}_joint" type="hinge" axis="{ax_fwd}" range="-0.02 {EL_FOLD_MAX_RAD + 0.02:.6f}" limited="true" armature="0.0008" damping="0.008"/>
              <inertial pos="-0.01 {s * 0.090:.3f} 0" mass="0.022" diaginertia="0.00014 0.00003 0.00016"/>
              <geom name="wing_for_geom_{side}" class="mech_visual" mesh="m_forearm_{side}" material="mat_wing_tan"/>
              <site name="site_for_bellcrank_{side}" pos="+0.020 {s * 0.028:.4f} +0.012" size="0.0020" material="mat_ti"/>
              <site name="cable_elbow_anchor_{side}" pos="-0.008 {s * 0.006:.4f} +0.009" size="0.0018" material="mat_brass"/>
              <site name="site_wrist_{side}" pos="0 {s * 0.180:.4f} 0" size="0.0010" rgba="0 0 0 0" group="3"/>

              <!-- Active Leading-Edge Alula Thumb Slot -->
              <body name="alula_{side}" pos="+0.024 {s * 0.145:.4f} +0.006">
                <joint name="alula_{side}_joint" type="hinge" axis="{ax_twist}" range="0 0.44" limited="true" armature="0.0002" damping="0.006"/>
                <inertial pos="0 {s * 0.030:.3f} 0" mass="0.003" diaginertia="3e-6 2e-6 4e-6"/>
                <geom name="alula_geom_{side}" class="mech_visual" mesh="m_alula_{side}" material="mat_wing_tan"/>
              </body>

              <!-- Forearm Secondary Feathers S1..S4 (individual staggered hinges) -->
{chr(10).join(sec_xml)}

              <!-- SEGMENT 3: Hand / Carpometacarpus (0 -> 115 mm, Z-folds back 0 -> +166 deg!) -->
              <body name="wing_hand_{side}" pos="0 {s * 0.180:.4f} +0.0025">
                <joint name="wrist_fold_{side}_joint" type="hinge" axis="{ax_aft}" range="-0.02 {WR_FOLD_MAX_RAD + 0.02:.6f}" limited="true" armature="0.0006" damping="0.006"/>
                <inertial pos="0 {s * 0.055:.3f} 0" mass="0.016" diaginertia="0.00006 0.00002 0.00007"/>
                <geom name="wing_hnd_geom_{side}" class="mech_visual" mesh="m_hand_{side}" material="mat_wing_brown"/>
                <site name="site_hnd_bellcrank_{side}" pos="+0.016 {s * 0.022:.4f} +0.011" size="0.0020" material="mat_ti"/>
                <site name="cable_wrist_anchor_{side}" pos="-0.008 {s * 0.005:.4f} +0.005" size="0.0018" material="mat_brass"/>

                <!-- Slotted Outer Primary Feathers P6..P10 (fan wide to 1.50 m -> stack flush back when folded!) -->
{chr(10).join(prim_xml)}
              </body>
            </body>
          </body>
        </body>
      </body>""")

    xml = f"""<mujoco model="stage1_folding_wings_bench">
  <compiler meshdir="../meshes"/>
  <include file="aquila_defaults.xml"/>

  <visual>
    <global offwidth="1280" offheight="800"/>
    <quality shadowsize="4096"/>
    <map znear="0.005" zfar="80" shadowclip="2.5"/>
  </visual>

  <asset>
    <material name="mat_wing_brown" rgba="0.34 0.22 0.12 1" specular="0.18" shininess="0.28"/>
    <material name="mat_wing_tan" rgba="0.52 0.37 0.22 1" specular="0.18" shininess="0.28"/>
    <material name="mat_wing_tip" rgba="0.23 0.16 0.10 1" specular="0.22" shininess="0.32"/>
    <material name="mat_dyneema" rgba="0.95 0.90 0.72 1" specular="0.10" shininess="0.20"/>

    <mesh name="m_g12" file="drivetrain/gear_12t_m05.obj"/>
    <mesh name="m_g60" file="drivetrain/gear_60t_m05.obj"/>
    <mesh name="m_g10" file="drivetrain/gear_10t_m08.obj"/>
    <mesh name="m_g48" file="drivetrain/gear_48t_m08.obj"/>
    <mesh name="m_motor_stator" file="drivetrain/motor_stator_clean.obj"/>
    <mesh name="m_motor_bell" file="drivetrain/motor_bell_clean.obj"/>
    <mesh name="m_motor_shaft" file="drivetrain/motor_shaft_4mm.obj"/>
    <mesh name="m_crank" file="drivetrain/crank_arm_21mm.obj"/>
    <mesh name="m_conrod" file="drivetrain/conrod_65mm.obj"/>
    <mesh name="m_bench_chassis" file="fold_wing/wing_bench_chassis.obj"/>
    <mesh name="m_fold_servo" file="fold_wing/fold_servo_body.obj"/>
    <mesh name="m_servo_horn" file="fold_wing/fold_servo_horn.obj"/>
{chr(10).join(mesh_assets)}
  </asset>

  <worldbody>
    <light pos="0.8 -1.0 1.8" dir="-0.35 0.45 -0.82" diffuse="0.96 0.96 0.96" castshadow="true"/>
    <light pos="-0.6 0.8 1.5" dir="0.35 -0.45 -0.75" diffuse="0.38 0.38 0.42" castshadow="false"/>
    <geom name="floor" type="plane" size="5 5 0.1" pos="0 0 0" material="mat_floor"/>

    <!-- Clean Lab Wing Test Pedestal (Z = 0.52 m so 1.50 m wings flap & fold clear of table!) -->
    <body name="pedestal_stand" pos="0 0 0">
      <geom name="ped_base" type="cylinder" size="0.17 0.008" pos="-0.02 0 0.008" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
      <geom name="ped_mast" type="cylinder" size="0.011 0.245" pos="-0.02 0 0.253" material="mat_alu" contype="0" conaffinity="0" group="1"/>
      <geom name="ped_head" type="cylinder" size="0.018 0.014" pos="-0.02 0 0.500" material="mat_ti" contype="0" conaffinity="0" group="1"/>

      <body name="bench_rig" pos="0 0 0.520">
        <geom name="chassis_geom" class="mech_visual" mesh="m_bench_chassis" material="mat_carbon"/>

{chr(10).join(bays)}
      </body>
    </body>
  </worldbody>

  <tendon>
{chr(10).join(tendon_rows)}
  </tendon>

  <equality>
    <joint name="eq_s1_l" joint1="layshaft_l_joint" joint2="motor_l_joint" polycoef="0 -0.2000000000000000 0 0 0"/>
    <joint name="eq_s2_l" joint1="crank_l_joint" joint2="layshaft_l_joint" polycoef="0 -0.20833333333333334 0 0 0"/>
    <joint name="eq_s1_r" joint1="layshaft_r_joint" joint2="motor_r_joint" polycoef="0 -0.2000000000000000 0 0 0"/>
    <joint name="eq_s2_r" joint1="crank_r_joint" joint2="layshaft_r_joint" polycoef="0 -0.20833333333333334 0 0 0"/>
    <connect name="eq_pin_b_l" body1="conrod_l" body2="rocker_l" anchor="0 0 0.065000"/>
    <connect name="eq_pin_b_r" body1="conrod_r" body2="rocker_r" anchor="0 0 0.065000"/>
{chr(10).join(eq_rows)}
  </equality>

  <!-- Native MuJoCo Control Sliders:
       0: Flap_Throttle (0..1) -> dual X2830 motor flap governor (0 / 0.8..4.5 Hz)
       1: SlowMo (0.05..1)      -> simulation playback speed
       2: Camera_Preset (0..3)  -> 0 Overview | 1 Fold Servo Close-up | 2 Wrist Feather Fan | 3 Top Planform
       3: Wing_Fold (0..1)      -> 0.0 = 1.50 m Open Flight | 0.48 = M-Swoop | 1.0 = ~0.39 m Compact Tuck
       4: Root_Twist (-0.2..0.2)
       5: Alula_Slot (0..0.44) -->
  <actuator>
    <general name="Flap_Throttle (0..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>
    <general name="SlowMo (0.05..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0.05 1.0"/>
    <general name="Camera_Preset (0..3)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 3"/>
    <position name="Wing_Fold (0..1)" joint="shoulder_sweep_l_joint" kp="42.0" kv="2.8" ctrllimited="true" ctrlrange="0 {SH_SWEEP_MAX_RAD:.6f}"/>
    <position name="Root_Twist_L (-0.2..0.2)" joint="twist_l_joint" kp="8.0" kv="0.5" ctrllimited="true" ctrlrange="-0.22 0.22"/>
    <position name="Root_Twist_R (-0.2..0.2)" joint="twist_r_joint" kp="8.0" kv="0.5" ctrllimited="true" ctrlrange="-0.22 0.22"/>
    <position name="Alula_Slot (0..0.44)" joint="alula_l_joint" kp="4.0" kv="0.3" ctrllimited="true" ctrlrange="0 0.44"/>
  </actuator>
</mujoco>
"""
    out_path.write_text(xml, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    meshes = build_all_stage1_wing_meshes()
    print(f"Generated Stage 1 wing meshes: {len(meshes)} files in {FOLD_MESH_DIR}")
    mjcf = write_stage1_wing_bench_mjcf()
    print(f"Generated Stage 1 wing MJCF: {mjcf}")
