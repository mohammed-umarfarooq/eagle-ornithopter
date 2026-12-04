"""
Stage 3 Parametric CAD & MJCF Builder: Clean Lab Integrated Eagle (Stage 1 Folding Wings + Stage 2 RAVEN Legs).
Reuses all verified Stage 1 (`meshes/fold_wing/` + `meshes/drivetrain/`) and Stage 2 (`meshes/raven_legs/`) parts
with zero duplication, adds clean contoured torso fairing, 2-DOF horizon head/beak, 3-DOF fanned raptor tail,
and active sliding 145 g 3S LiPo + XT60 leads inside a spacious gridded lab test arena (30m x 30m flat floor).
"""
from __future__ import annotations

import math
from pathlib import Path

from .build_m1_drivetrain_cad import ASSEMBLY_DIR, _box, _cylinder_yz, _write_obj
from .build_stage1_wing_bench import (
    EL_FOLD_MAX_RAD,
    PRIMARY_SPECS,
    SECONDARY_SPECS,
    SH_SWEEP_MAX_RAD,
    TERTIAL_SPECS,
    WR_FOLD_MAX_RAD,
    _build_feather_blade_obj,
    build_all_stage1_wing_meshes,
)
from .build_stage2_leg_bench import (
    L1_FEMUR,
    L2_TIBIA,
    L3_TARSUS,
    STAND_ANKLE_PITCH,
    STAND_FOOT_PITCH,
    STAND_HIP_PITCH,
    STAND_KNEE_PITCH,
    _cylinder_y,
    build_all_stage2_leg_meshes,
)

INT_MESH_DIR = ASSEMBLY_DIR / "meshes" / "integrated_bird"

# Wing/drivetrain offset ahead of chassis origin so torso CoM sits cleanly over hip station even when wings Z-fold
X_DRIVE_OFF = +0.025
X_HIP_POS = -0.012
Y_HIP_POS = 0.058
Z_HIP_POS = -0.072  # Safely below shoulder/drivetrain (motor Z=-29mm, g48 bottom=-84mm at Y=+/-10mm; hips at Y=+/-58mm!)

TAIL_SPECS = [
    # (name, angle_deg_spread, length, chord) — matches specs.yaml ~0.220m rectrices fanning to ~0.40m flare span!
    ("t_l3", +24.0, 0.208, 0.048),
    ("t_l2", +12.0, 0.218, 0.050),
    ("t_mid", 0.0, 0.224, 0.052),
    ("t_r2", -12.0, 0.218, 0.050),
    ("t_r3", -24.0, 0.208, 0.048),
]


def _site_look_quat(dx: float, dy: float, dz: float) -> str:
    """Return 'w x y z' quaternion aligning site +Z ray axis with vector (dx, dy, dz)."""
    n = math.sqrt(dx * dx + dy * dy + dz * dz)
    if n < 1e-9:
        return "1 0 0 0"
    ux, uy, uz = dx / n, dy / n, dz / n
    if uz > 0.999999:
        return "1 0 0 0"
    if uz < -0.999999:
        return "0 1 0 0"
    qw = 1.0 + uz
    qx = -uy
    qy = ux
    qz = 0.0
    qn = math.sqrt(qw * qw + qx * qx + qy * qy)
    return f"{qw / qn:.6f} {qx / qn:.6f} {qy / qn:.6f} {qz:.6f}"


def _loft_x_rings(
    sections: list[tuple[float, float, float, float, float]],
    segs: int = 12,
    verts: list | None = None,
    faces: list | None = None,
) -> tuple[list, list]:
    """Build a watertight lofted hull along X from (x, y_half, z_center, z_bot_half, z_top_half) sections."""
    v = verts if verts is not None else []
    f = faces if faces is not None else []
    base = len(v)
    rings: list[list[int]] = []
    for x, ry, zc, rzb, rzt in sections:
        ring: list[int] = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            rz = rzt if sa >= 0.0 else rzb
            ring.append(len(v))
            v.append((x, ry * ca, zc + rz * sa))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segs):
            j = (i + 1) % segs
            f.append((r0[i], r0[j], r1[j], r1[i]))
    # Closed end caps
    x0, _, zc0, *_ = sections[0]
    c0 = len(v)
    v.append((x0, 0.0, zc0))
    for i in range(segs):
        j = (i + 1) % segs
        f.append((c0, rings[0][j], rings[0][i]))
    x1, _, zc1, *_ = sections[-1]
    c1 = len(v)
    v.append((x1, 0.0, zc1))
    for i in range(segs):
        j = (i + 1) % segs
        f.append((c1, rings[-1][i], rings[-1][j]))
    return v, f


def build_all_stage3_meshes() -> dict[str, Path]:
    """Ensure Stage 1 + Stage 2 meshes exist and generate Stage 3 torso, head, and fan-tail meshes."""
    out: dict[str, Path] = {}
    out.update(build_all_stage1_wing_meshes())
    out.update(build_all_stage2_leg_meshes())
    INT_MESH_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Sculpted Open-Bay Cutaway Eagle Skeleton (aerodynamic prow + dorsal tailboom + open gearbox/LiPo bay!)
    v_tr, f_tr = [], []
    # Tapered dorsal spine / tailboom (-0.275 tail -> +0.115 shoulder -> +0.180 neck collar)
    _loft_x_rings([
        (-0.275, 0.012, -0.002, 0.005, 0.005),
        (-0.180, 0.016, +0.000, 0.007, 0.007),
        (-0.060, 0.022, +0.002, 0.010, 0.011),
        (+0.030, 0.022, +0.004, 0.011, 0.012),
        (+0.110, 0.020, +0.006, 0.012, 0.012),
        (+0.180, 0.016, +0.012, 0.010, 0.010),
    ], segs=12, verts=v_tr, faces=f_tr)
    # Forward chest prow + vertical tie to dorsal spine + continuous aft LiPo/hip rib frame (zero floating struts!)
    _loft_x_rings([
        (+0.088, 0.011, -0.036, 0.007, 0.008),
        (+0.118, 0.013, -0.025, 0.009, 0.010),
        (+0.148, 0.012, -0.006, 0.009, 0.011),
        (+0.178, 0.010, +0.012, 0.008, 0.009),
    ], segs=12, verts=v_tr, faces=f_tr)
    _box(+0.084, +0.092, -0.010, +0.010, -0.038, +0.004, v_tr, f_tr)
    # Shoulder cross-spars tying dorsal spine out to L/R wing rocker pillars without hanging stubs
    _box(X_DRIVE_OFF + 0.001, X_DRIVE_OFF + 0.007, -0.008, +0.052, -0.003, +0.004, v_tr, f_tr)
    _box(X_DRIVE_OFF - 0.023, X_DRIVE_OFF - 0.017, -0.052, +0.008, -0.003, +0.004, v_tr, f_tr)
    # Continuous sliding LiPo rail tray (-0.094..+0.008) + vertical ribs locking rails to spine & hip crossbeam
    for sy in (-1.0, +1.0):
        _box(-0.094, +0.008, sy * 0.021 - 0.0018, sy * 0.021 + 0.0018, -0.039, -0.033, v_tr, f_tr)
        _box(X_HIP_POS - 0.004, X_HIP_POS + 0.004, sy * 0.021 - 0.0018, sy * 0.021 + 0.0018, Z_HIP_POS, +0.002, v_tr, f_tr)
    _box(X_HIP_POS - 0.015, X_HIP_POS + 0.015, -0.056, +0.056, Z_HIP_POS - 0.007, Z_HIP_POS + 0.011, v_tr, f_tr)
    p_tr = INT_MESH_DIR / "eagle_torso_chassis.obj"
    _write_obj(p_tr, v_tr, f_tr)
    out[p_tr.name] = p_tr

    # 2. Sculpted Golden Eagle Cranium & Hooked Raptor Beak
    v_hd, f_hd = [], []
    _loft_x_rings([
        (-0.018, 0.016, +0.002, 0.012, 0.013),
        (+0.000, 0.021, +0.004, 0.016, 0.019),
        (+0.020, 0.019, +0.005, 0.015, 0.018),
        (+0.036, 0.014, +0.003, 0.011, 0.012),
    ], segs=14, verts=v_hd, faces=f_hd)
    p_hd = INT_MESH_DIR / "eagle_head.obj"
    _write_obj(p_hd, v_hd, f_hd)
    out[p_hd.name] = p_hd

    v_bk, f_bk = [], []
    _loft_x_rings([
        (+0.030, 0.011, +0.003, 0.008, 0.010),
        (+0.044, 0.008, +0.002, 0.006, 0.008),
        (+0.057, 0.005, -0.001, 0.004, 0.006),
        (+0.066, 0.0025, -0.006, 0.003, 0.004),
        (+0.071, 0.0010, -0.012, 0.002, 0.002),
    ], segs=10, verts=v_bk, faces=f_bk)
    p_bk = INT_MESH_DIR / "eagle_beak.obj"
    _write_obj(p_bk, v_bk, f_bk)
    out[p_bk.name] = p_bk

    # 3. 4-DOF Tail Gimbal Hub + Micro-Servos + Brass Horns + 0.22 m Fan Rectrix Feathers
    v_tg, f_tg = [], []
    _box(-0.022, +0.010, -0.018, +0.018, -0.007, +0.007, v_tg, f_tg)
    _cylinder_yz(-0.008, +0.004, 0.005, +0.014, +0.012, 12, v_tg, f_tg)
    _cylinder_yz(-0.008, +0.004, 0.005, -0.014, +0.012, 12, v_tg, f_tg)
    p_tg = INT_MESH_DIR / "tail_gimbal_hub.obj"
    _write_obj(p_tg, v_tg, f_tg)
    out[p_tg.name] = p_tg

    v_ts, f_ts = [], []
    _box(-0.011, +0.011, -0.006, +0.006, -0.008, +0.008, v_ts, f_ts)
    _cylinder_y(0.0, -0.009, +0.009, 0.0, 0.0055, 14, v_ts, f_ts)
    p_ts = INT_MESH_DIR / "tail_servo_body.obj"
    _write_obj(p_ts, v_ts, f_ts)
    out[p_ts.name] = p_ts

    v_th, f_th = [], []
    _cylinder_y(0.0, -0.002, +0.002, 0.0, 0.0045, 14, v_th, f_th)
    _box(-0.003, +0.003, -0.002, +0.002, 0.0, +0.017, v_th, f_th)
    _cylinder_y(0.0, -0.0025, +0.0025, +0.016, 0.0025, 12, v_th, f_th)
    p_th = INT_MESH_DIR / "tail_servo_horn.obj"
    _write_obj(p_th, v_th, f_th)
    out[p_th.name] = p_th

    for tname, _, tlen, tch in TAIL_SPECS:
        p_tf = INT_MESH_DIR / f"tail_{tname}.obj"
        _build_feather_blade_obj(p_tf, 1.0, length=tlen, chord_max=tch, slotted_tip=False)
        out[p_tf.name] = p_tf

    # 4. Outer Realistic Golden Eagle Cover Shells (NACA-teardrop fairing hugging gears tightly with zero belly bloat)
    # 4a. Sleek Dorsal Mantle Carapace (arched nape into slim aerodynamic tail-cone)
    v_bm, f_bm = [], []
    _loft_x_rings([
        (-0.278, 0.014, -0.001, 0.007, 0.010),
        (-0.210, 0.019, +0.001, 0.009, 0.014),
        (-0.120, 0.028, +0.004, 0.011, 0.019),
        (-0.030, 0.041, +0.006, 0.013, 0.023),
        (+0.045, 0.047, +0.008, 0.014, 0.025),
        (+0.105, 0.041, +0.009, 0.013, 0.023),
        (+0.150, 0.030, +0.011, 0.012, 0.019),
        (+0.180, 0.021, +0.012, 0.011, 0.015),
    ], segs=22, verts=v_bm, faces=f_bm)
    p_bm = INT_MESH_DIR / "eagle_body_mantle.obj"
    _write_obj(p_bm, v_bm, f_bm)
    out[p_bm.name] = p_bm

    # 4b. Sleek Falcon/Eagle Teardrop Breast Fairing (no pot-belly pouch; max depth strictly around g48 + smooth boat-tail)
    v_bb, f_bb = [], []
    bb_rings = []
    bb_segs = 24
    # (x_pos, ry_max, z_mid, rz_up, rz_dn, keel_taper)
    bb_sections = [
        (-0.272, 0.013, -0.002, 0.008, 0.006, 0.80),
        (-0.190, 0.019, -0.004, 0.012, 0.013, 0.72),
        (-0.115, 0.027, -0.008, 0.016, 0.022, 0.68),
        (-0.055, 0.038, -0.016, 0.024, 0.036, 0.72),
        (-0.010, 0.049, -0.024, 0.030, 0.056, 0.78),
        (+0.025, 0.055, -0.028, 0.035, 0.064, 0.86),
        (+0.052, 0.054, -0.028, 0.035, 0.064, 0.86),
        (+0.088, 0.044, -0.020, 0.029, 0.050, 0.76),
        (+0.132, 0.032, -0.007, 0.022, 0.033, 0.78),
        (+0.180, 0.021, +0.011, 0.015, 0.015, 0.85),
    ]
    for x_p, rym, zm, rzu, rzd, kt in bb_sections:
        ring = []
        for i in range(bb_segs):
            a = 2.0 * math.pi * i / bb_segs
            ca, sa = math.cos(a), math.sin(a)
            # Pinch lower cross-section into an eagle sternum V-keel instead of a round barrel belly
            keel_scale = 1.0 - (1.0 - kt) * max(0.0, -sa) ** 1.25
            vy = rym * keel_scale * ca
            vz = zm + (rzu if sa >= 0.0 else rzd) * sa
            ring.append(len(v_bb))
            v_bb.append((x_p, vy, vz))
        bb_rings.append(ring)
    for k in range(len(bb_rings) - 1):
        r0, r1 = bb_rings[k], bb_rings[k + 1]
        for i in range(bb_segs):
            j = (i + 1) % bb_segs
            f_bb.append((r0[i], r0[j], r1[j], r1[i]))
    c_bb0 = len(v_bb)
    v_bb.append((bb_sections[0][0], 0.0, bb_sections[0][2]))
    c_bb1 = len(v_bb)
    v_bb.append((bb_sections[-1][0], 0.0, bb_sections[-1][2]))
    for i in range(bb_segs):
        j = (i + 1) % bb_segs
        f_bb.append((c_bb0, bb_rings[0][j], bb_rings[0][i]))
        f_bb.append((c_bb1, bb_rings[-1][i], bb_rings[-1][j]))
    p_bb = INT_MESH_DIR / "eagle_body_breast.obj"
    _write_obj(p_bb, v_bb, f_bb)
    out[p_bb.name] = p_bb

    # 4c. Neck Nape & Throat Plumage Collar (on head_neck, smooth flush tuck into mantle/breast across pan/tilt)
    v_nk, f_nk = [], []
    nk_rings = []
    for x_pos, ry, rz, z_off, scallop in [
        (-0.048, 0.028, 0.022, -0.003, 0.0008),
        (-0.030, 0.029, 0.024, -0.001, 0.0012),
        (-0.014, 0.026, 0.023, +0.001, 0.0006),
        (+0.006, 0.020, 0.020, +0.003, 0.0),
    ]:
        ring = []
        for i in range(24):
            a = 2.0 * math.pi * i / 24
            sc = 1.0 + (scallop / max(0.01, ry)) * math.cos(8.0 * a)
            ring.append(len(v_nk))
            v_nk.append((x_pos, ry * sc * math.sin(a), z_off + rz * sc * math.cos(a)))
        nk_rings.append(ring)
    for k in range(len(nk_rings) - 1):
        r0, r1 = nk_rings[k], nk_rings[k + 1]
        for i in range(24):
            j = (i + 1) % 24
            f_nk.append((r0[i], r1[i], r1[j], r0[j]))
    p_nk = INT_MESH_DIR / "eagle_neck_collar.obj"
    _write_obj(p_nk, v_nk, f_nk)
    out[p_nk.name] = p_nk

    # 4d. Sculpted Raptor Brow Ridges & Fleshy Yellow Cere (attached to head_neck)
    v_ce, f_ce = [], []
    _loft_x_rings([
        (+0.025, 0.013, +0.004, 0.009, 0.011),
        (+0.034, 0.011, +0.004, 0.008, 0.010),
        (+0.042, 0.0085, +0.003, 0.0065, 0.0085),
    ], segs=14, verts=v_ce, faces=f_ce)
    p_ce = INT_MESH_DIR / "eagle_cere.obj"
    _write_obj(p_ce, v_ce, f_ce)
    out[p_ce.name] = p_ce

    v_br, f_br = [], []
    for sy in (-1.0, +1.0):
        _loft_x_rings([
            (+0.006, 0.003, +0.014, 0.0025, 0.003),
            (+0.018, 0.004, +0.015, 0.0030, 0.0035),
            (+0.030, 0.003, +0.013, 0.0025, 0.0025),
        ], segs=8, verts=v_br, faces=f_br)
        for vi in range(len(v_br) - 26, len(v_br)):
            vx, vy, vz = v_br[vi]
            v_br[vi] = (vx, vy + sy * 0.0155, vz)
    p_br = INT_MESH_DIR / "eagle_brow.obj"
    _write_obj(p_br, v_br, f_br)
    out[p_br.name] = p_br

    # 4e. Wing-Root Scapular Covert Fairing (spanwise-lofted fairing on wing_root_l/r blending smoothly into humerus)
    for side, s in [("l", +1.0), ("r", -1.0)]:
        v_wc, f_wc = [], []
        rings_wc = []
        # Stations along span Y: (y_rel, x_center, z_center, rx_chord, rz_thick) swept along wing leading edge
        for y_rel, xc, zc, rxc, rzt in [
            (-0.012 * s, -0.010, +0.003, 0.038, 0.015),
            (+0.015 * s, -0.015, +0.004, 0.048, 0.018),
            (+0.065 * s, -0.024, +0.004, 0.046, 0.015),
            (+0.145 * s, -0.042, +0.003, 0.038, 0.009),
            (+0.235 * s, -0.062, +0.001, 0.022, 0.003),
        ]:
            ring = []
            for i in range(16):
                a = 2.0 * math.pi * i / 16
                ring.append(len(v_wc))
                v_wc.append((xc + rxc * math.cos(a), y_rel, zc + rzt * math.sin(a)))
            rings_wc.append(ring)
        for k in range(len(rings_wc) - 1):
            r0, r1 = rings_wc[k], rings_wc[k + 1]
            for i in range(16):
                j = (i + 1) % 16
                if s > 0:
                    f_wc.append((r0[i], r0[j], r1[j], r1[i]))
                else:
                    f_wc.append((r0[i], r1[i], r1[j], r0[j]))
        # End caps so shoulder/distal covert transitions are watertight
        c0 = len(v_wc)
        v_wc.append((-0.010, -0.012 * s, +0.003))
        c1 = len(v_wc)
        v_wc.append((-0.062, +0.235 * s, +0.001))
        for i in range(16):
            j = (i + 1) % 16
            if s > 0:
                f_wc.append((c0, rings_wc[0][j], rings_wc[0][i]))
                f_wc.append((c1, rings_wc[-1][i], rings_wc[-1][j]))
            else:
                f_wc.append((c0, rings_wc[0][i], rings_wc[0][j]))
                f_wc.append((c1, rings_wc[-1][j], rings_wc[-1][i]))
        p_wc = INT_MESH_DIR / f"wing_covert_{side}.obj"
        _write_obj(p_wc, v_wc, f_wc)
        out[p_wc.name] = p_wc

    # 4f. Tail Base Covert Hood (attached to tail_gimbal, shielding servos/horns/clevis)
    v_tc, f_tc = [], []
    _loft_x_rings([
        (-0.095, 0.036, +0.001, 0.007, 0.009),
        (-0.050, 0.032, +0.002, 0.010, 0.012),
        (+0.000, 0.025, +0.001, 0.011, 0.014),
        (+0.048, 0.020, +0.001, 0.010, 0.013),
    ], segs=16, verts=v_tc, faces=f_tc)
    p_tc = INT_MESH_DIR / "tail_covert_hood.obj"
    _write_obj(p_tc, v_tc, f_tc)
    out[p_tc.name] = p_tc

    # 4g. Full Fit-to-CAD Feathered Leg Trousers & Hip Fairings (wrap hip servos, full 79mm femur, full 99mm tibia, 74mm tarsus)
    def _build_z_cover(path: Path, stations: list[tuple[float, float, float, float, float]], segs: int = 16) -> None:
        vv, ff, rlist = [], [], []
        for zp, xc, yc, rx, ry in stations:
            rg = []
            for ii in range(segs):
                aa = 2.0 * math.pi * ii / segs
                rg.append(len(vv))
                vv.append((xc + rx * math.cos(aa), yc + ry * math.sin(aa), zp))
            rlist.append(rg)
        for kk in range(len(rlist) - 1):
            r0, r1 = rlist[kk], rlist[kk + 1]
            for ii in range(segs):
                jj = (ii + 1) % segs
                ff.append((r0[ii], r1[ii], r1[jj], r0[jj]))
        cc0 = len(vv)
        vv.append((stations[0][1], stations[0][2], stations[0][0]))
        cc1 = len(vv)
        vv.append((stations[-1][1], stations[-1][2], stations[-1][0]))
        for ii in range(segs):
            jj = (ii + 1) % segs
            ff.append((cc0, rlist[0][ii], rlist[0][jj]))
            ff.append((cc1, rlist[-1][jj], rlist[-1][ii]))
        _write_obj(path, vv, ff)

    for side, s in [("l", +1.0), ("r", -1.0)]:
        # Hip Yoke Fairing: encloses hip_servo + knee_servo + horn with rounded upper flank blend
        p_hc = INT_MESH_DIR / f"hip_yoke_cover_{side}.obj"
        _build_z_cover(p_hc, [
            (+0.040, -0.006, s * 0.000, 0.024, 0.014),
            (+0.028, -0.008, s * 0.005, 0.035, 0.022),
            (+0.010, -0.009, s * 0.008, 0.038, 0.026),
            (-0.006, -0.006, s * 0.008, 0.036, 0.025),
            (-0.018, -0.004, s * 0.006, 0.030, 0.022),
        ], segs=18)
        out[p_hc.name] = p_hc

        # Full Femur Breeches (+0.022 -> -0.086 wrapping L1_FEMUR=72mm + knee pin -0.0792 + rod_knee side path)
        p_thc = INT_MESH_DIR / f"leg_thigh_cover_{side}.obj"
        _build_z_cover(p_thc, [
            (+0.024, -0.004, s * 0.006, 0.028, 0.024),
            (-0.012, -0.002, s * 0.005, 0.030, 0.025),
            (-0.048, +0.000, s * 0.003, 0.026, 0.022),
            (-0.086, +0.000, s * 0.001, 0.020, 0.019),
        ], segs=16)
        out[p_thc.name] = p_thc

        # Full Tibia Drumstick Trousers with rounded knee cap dome (+0.033 -> -0.100)
        p_shc = INT_MESH_DIR / f"leg_shin_cover_{side}.obj"
        _build_z_cover(p_shc, [
            (+0.033, +0.002, s * 0.003, 0.013, 0.012),
            (+0.024, +0.003, s * 0.004, 0.023, 0.020),
            (-0.008, +0.001, s * 0.003, 0.025, 0.022),
            (-0.045, -0.004, s * 0.001, 0.022, 0.017),
            (-0.078, -0.001, +0.000, 0.015, 0.014),
            (-0.100, +0.000, +0.000, 0.012, 0.014),
        ], segs=16)
        out[p_shc.name] = p_shc

    # Full Tarsus Scaled Podotheca (+0.006 -> -0.073 enclosing -0.019 spur horn & distal +/-0.012 talon axle)
    p_tac = INT_MESH_DIR / "leg_tarsus_cover.obj"
    _build_z_cover(p_tac, [
        (+0.006, -0.005, 0.0, 0.014, 0.012),
        (-0.016, -0.008, 0.0, 0.016, 0.012),
        (-0.044, -0.002, 0.0, 0.009, 0.009),
        (-0.073, +0.000, 0.0, 0.009, 0.013),
    ], segs=14)
    out[p_tac.name] = p_tac

    return out


def assemble_integrated_eagle_mjcf(
    *,
    model_name: str,
    mjcf_out: Path,
    world_assets: str,
    world_body: str,
    spawn_pos: tuple[float, float, float] = (0.0, 0.0, 0.286),
    zfar: float = 180.0,
    shadowclip: float = 4.0,
    wind_actuator_label: str = "Lab_Wind_mps (0..12)",
    wind_ctrl_range: str = "0 12",
    extra_equality: str = "",
) -> Path:
    """Assemble the complete 0.950 kg Stage 3 eagle inside any supplied world environment."""
    out_path = mjcf_out
    out_path.parent.mkdir(parents=True, exist_ok=True)

    mesh_assets = [
        '    <mesh name="m_g12" file="drivetrain/gear_12t_m05.obj"/>',
        '    <mesh name="m_g60" file="drivetrain/gear_60t_m05.obj"/>',
        '    <mesh name="m_g10" file="drivetrain/gear_10t_m08.obj"/>',
        '    <mesh name="m_g48" file="drivetrain/gear_48t_m08.obj"/>',
        '    <mesh name="m_motor_stator" file="drivetrain/motor_stator_clean.obj"/>',
        '    <mesh name="m_motor_bell" file="drivetrain/motor_bell_clean.obj"/>',
        '    <mesh name="m_motor_shaft" file="drivetrain/motor_shaft_4mm.obj"/>',
        '    <mesh name="m_crank" file="drivetrain/crank_arm_21mm.obj"/>',
        '    <mesh name="m_conrod" file="drivetrain/conrod_65mm.obj"/>',
        '    <mesh name="m_fold_servo" file="fold_wing/fold_servo_body.obj"/>',
        '    <mesh name="m_servo_horn" file="fold_wing/fold_servo_horn.obj"/>',
        '    <mesh name="m_battery" file="raven_legs/payload_lipo_3s.obj"/>',
        '    <mesh name="m_leg_servo" file="raven_legs/leg_servo_drum.obj"/>',
        '    <mesh name="m_leg_horn" file="raven_legs/leg_servo_horn.obj"/>',
        '    <mesh name="m_torso" file="integrated_bird/eagle_torso_chassis.obj"/>',
        '    <mesh name="m_head" file="integrated_bird/eagle_head.obj"/>',
        '    <mesh name="m_beak" file="integrated_bird/eagle_beak.obj"/>',
        '    <mesh name="m_tail_hub" file="integrated_bird/tail_gimbal_hub.obj"/>',
        '    <mesh name="m_tail_servo" file="integrated_bird/tail_servo_body.obj"/>',
        '    <mesh name="m_tail_horn" file="integrated_bird/tail_servo_horn.obj"/>',
        '    <mesh name="m_body_mantle" file="integrated_bird/eagle_body_mantle.obj"/>',
        '    <mesh name="m_body_breast" file="integrated_bird/eagle_body_breast.obj"/>',
        '    <mesh name="m_neck_collar" file="integrated_bird/eagle_neck_collar.obj"/>',
        '    <mesh name="m_cere" file="integrated_bird/eagle_cere.obj"/>',
        '    <mesh name="m_brow" file="integrated_bird/eagle_brow.obj"/>',
        '    <mesh name="m_tail_covert" file="integrated_bird/tail_covert_hood.obj"/>',
        '    <mesh name="m_hip_yoke_cover_l" file="integrated_bird/hip_yoke_cover_l.obj"/>',
        '    <mesh name="m_hip_yoke_cover_r" file="integrated_bird/hip_yoke_cover_r.obj"/>',
        '    <mesh name="m_leg_thigh_cover_l" file="integrated_bird/leg_thigh_cover_l.obj"/>',
        '    <mesh name="m_leg_thigh_cover_r" file="integrated_bird/leg_thigh_cover_r.obj"/>',
        '    <mesh name="m_leg_shin_cover_l" file="integrated_bird/leg_shin_cover_l.obj"/>',
        '    <mesh name="m_leg_shin_cover_r" file="integrated_bird/leg_shin_cover_r.obj"/>',
        '    <mesh name="m_leg_tarsus_cover" file="integrated_bird/leg_tarsus_cover.obj"/>',
        '    <mesh name="m_wing_covert_l" file="integrated_bird/wing_covert_l.obj"/>',
        '    <mesh name="m_wing_covert_r" file="integrated_bird/wing_covert_r.obj"/>',
    ]
    for tname, *_ in TAIL_SPECS:
        mesh_assets.append(f'    <mesh name="m_{tname}" file="integrated_bird/tail_{tname}.obj"/>')

    bays: list[str] = []
    legs_xml: list[str] = []
    tendon_xml: list[str] = [
        """    <spatial name="xt60_red_lead" width="0.0018" material="mat_wire_red">
      <site site="bat_xt60_pos"/>
      <site site="cable_loop_pos"/>
      <site site="esc_pad_pos"/>
    </spatial>""",
        """    <spatial name="xt60_blk_lead" width="0.0018" material="mat_wire_blk">
      <site site="bat_xt60_neg"/>
      <site site="cable_loop_neg"/>
      <site site="esc_pad_neg"/>
    </spatial>""",
        '    <spatial name="rod_tail_pitch" width="0.0016" material="mat_ti"><site site="site_tail_horn_p"/><site site="site_tail_pitch_clevis"/></spatial>',
        '    <spatial name="rod_tail_roll" width="0.0016" material="mat_ti"><site site="site_tail_horn_r"/><site site="site_tail_roll_clevis"/></spatial>',
    ]
    eq_xml: list[str] = [
        '    <joint name="eq_s1_l" joint1="layshaft_l_joint" joint2="motor_l_joint" polycoef="0 -0.2000000000000000 0 0 0"/>',
        '    <joint name="eq_s2_l" joint1="crank_l_joint" joint2="layshaft_l_joint" polycoef="0 -0.20833333333333334 0 0 0"/>',
        '    <joint name="eq_s1_r" joint1="layshaft_r_joint" joint2="motor_r_joint" polycoef="0 -0.2000000000000000 0 0 0"/>',
        '    <joint name="eq_s2_r" joint1="crank_r_joint" joint2="layshaft_r_joint" polycoef="0 -0.20833333333333334 0 0 0"/>',
        '    <connect name="eq_pin_b_l" body1="conrod_l" body2="rocker_l" anchor="0 0 0.065000"/>',
        '    <connect name="eq_pin_b_r" body1="conrod_r" body2="rocker_r" anchor="0 0 0.065000"/>',
        '    <joint name="eq_tail_horn_p" joint1="tail_horn_p_joint" joint2="tail_pitch_joint" polycoef="0 1.2 0 0 0" solref="0.004 1"/>',
        '    <joint name="eq_tail_horn_r" joint1="tail_horn_r_joint" joint2="tail_roll_joint" polycoef="0 1.2 0 0 0" solref="0.004 1"/>',
    ]

    # Symmetric fan spread couplings for outer 4 tail rectrices relative to master tail_t_l3_joint + Dyneema bridge
    tail_bodies: list[str] = []
    tail_sites: list[str] = []
    for tidx, (tname, tang_deg, tlen, _) in enumerate(TAIL_SPECS):
        z_t = (tidx - 2) * 0.0014
        tail_bodies.append(f"""          <body name="tail_{tname}" pos="-0.008 0 {z_t:.4f}" euler="0 0 {math.radians(tang_deg):.5f}">
            <joint name="tail_{tname}_joint" type="hinge" axis="0 0 1" armature="0.0004" damping="0.004"/>
            <inertial pos="-0.105 0 0" mass="0.005" diaginertia="5e-6 1.8e-5 2.2e-5"/>
            <geom name="geom_{tname}" class="mech_visual" mesh="m_{tname}" material="mat_wing_brown"/>
            <site name="site_tail_fan_{tname}" pos="-0.032 0 +0.004" size="0.0014" material="mat_brass"/>
          </body>""")
        tail_sites.append(f'      <site site="site_tail_fan_{tname}"/>')
        if tname != "t_mid":
            if tname == "t_l3":
                continue  # Master spread joint
            ratio = tang_deg / 24.0
            eq_xml.append(
                f'    <joint name="eq_tail_{tname}" joint1="tail_{tname}_joint" '
                f'joint2="tail_t_l3_joint" polycoef="0 {ratio:.4f} 0 0 0" solref="0.004 1"/>'
            )
    tendon_xml.append(f'    <spatial name="dyneema_tail_fan" width="0.0013" material="mat_dyneema">\n{chr(10).join(tail_sites)}\n    </spatial>')

    # 7 cols x 5 rows (35-ray) ToF solid-state Depth-Grid FOV mounted on head_neck
    dg_pitches_deg = (-14.0, -22.0, -31.0, -41.0, -52.0)
    dg_yaws_deg = (+36.0, +24.0, +12.0, 0.0, -12.0, -24.0, -36.0)
    depth_grid_sites: list[str] = []
    depth_grid_sensors: list[str] = []
    for r_idx, p_deg in enumerate(dg_pitches_deg):
        p_rad = math.radians(p_deg)
        cp, sp = math.cos(p_rad), math.sin(p_rad)
        for c_idx, y_deg in enumerate(dg_yaws_deg):
            y_rad = math.radians(y_deg)
            dx, dy, dz = cp * math.cos(y_rad), cp * math.sin(y_rad), sp
            dg_name = f"dg_r{r_idx}_c{c_idx}"
            depth_grid_sites.append(
                f'        <site name="site_{dg_name}" pos="+0.052 0 -0.012" quat="{_site_look_quat(dx, dy, dz)}" size="0.0014" rgba="0 0 0 0" group="3"/>'
            )
            depth_grid_sensors.append(
                f'    <rangefinder name="{dg_name}" site="site_{dg_name}" cutoff="160.0" noise="0.025"/>'
            )

    for side, s, x_s1_base, x_s2_base, x_crk_base in [
        ("l", +1.0, +0.0275, +0.0205, +0.0120),
        ("r", -1.0, +0.0025, -0.0045, -0.0120),
    ]:
        su = side.upper()
        x_s1 = x_s1_base + X_DRIVE_OFF
        x_s2 = x_s2_base + X_DRIVE_OFF
        x_crk = x_crk_base + X_DRIVE_OFF

        mesh_assets.extend([
            f'    <mesh name="m_rocker_{side}" file="fold_wing/rocker_cuff_{su}.obj"/>',
            f'    <mesh name="m_root_{side}" file="fold_wing/wing_root_hub_{su}.obj"/>',
            f'    <mesh name="m_humerus_{side}" file="fold_wing/wing_humerus_{su}.obj"/>',
            f'    <mesh name="m_forearm_{side}" file="fold_wing/wing_forearm_{su}.obj"/>',
            f'    <mesh name="m_alula_{side}" file="fold_wing/alula_{su}.obj"/>',
            f'    <mesh name="m_hand_{side}" file="fold_wing/wing_hand_{su}.obj"/>',
            f'    <mesh name="m_hip_yoke_{side}" file="raven_legs/hip_yoke_{su}.obj"/>',
            f'    <mesh name="m_femur_{side}" file="raven_legs/femur_{su}.obj"/>',
            f'    <mesh name="m_tibia_{side}" file="raven_legs/tibia_{su}.obj"/>',
            f'    <mesh name="m_tarsus_{side}" file="raven_legs/tarsus_{su}.obj"/>',
            f'    <mesh name="m_foot_hub_{side}" file="raven_legs/foot_hub_{su}.obj"/>',
            f'    <mesh name="m_toe_front_{side}" file="raven_legs/toe_front_{su}.obj"/>',
            f'    <mesh name="m_toe_rear_{side}" file="raven_legs/toe_rear_{su}.obj"/>',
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
        ax_twist = "0 -1 0"
        ax_aft = f"0 0 {s:.0f}"
        ax_fwd = f"0 0 {-s:.0f}"
        dx_s2_crk = x_s2 - x_crk
        dx_s1_s2 = x_s1 - x_s2
        x_fw = x_s1 + 0.0055
        y_fw_mid = s * 0.0300
        x_sh_col = X_DRIVE_OFF + (+0.0040 if side == "l" else -0.0200)
        x_wing_off = -0.0120 if side == "l" else +0.0120

        def _bridge(x0: float, x1: float, py: float, pz: float, rad: float) -> str:
            cx = 0.5 * (x0 + x1)
            hl = max(0.0015, 0.5 * abs(x1 - x0))
            return f'type="cylinder" size="{rad:.4f} {hl:.4f}" euler="0 1.5707963 0" pos="{cx:.6f} {py:.6f} {pz:.6f}" contype="0" conaffinity="0" group="1"'

        tert_xml, tert_sites = [], [f'      <site site="cable_humerus_anchor_{side}"/>']
        for fname, fx, fy_abs, fz, flen, _, deg_open, deg_fold, _ in TERTIAL_SPECS:
            eul_z = s * math.radians(deg_open)
            slope = math.radians(deg_fold - deg_open) / SH_SWEEP_MAX_RAD
            tert_xml.append(f"""            <body name="feather_{fname}_{side}" pos="{fx:.4f} {s * fy_abs:.4f} {fz:.4f}" euler="0 0 {eul_z:.6f}">
              <joint name="{fname}_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.00018" damping="0.0008"/>
              <inertial pos="{-0.45 * flen:.4f} 0 0" mass="0.0012" diaginertia="1.5e-6 4e-6 5e-6"/>
              <geom name="{fname}_geom_{side}" class="mech_visual" mesh="m_{fname}_{side}" material="mat_wing_brown"/>
              <site name="site_{fname}_horn_{side}" pos="+0.003 {-s * 0.008:.4f} +0.0095" size="0.0016" material="mat_brass"/>
            </body>""")
            tert_sites.append(f'      <site site="site_{fname}_horn_{side}"/>')
            eq_xml.append(
                f'    <joint name="eq_feath_{fname}_{side}" joint1="{fname}_{side}_joint" '
                f'joint2="shoulder_sweep_{side}_joint" polycoef="0 {slope:.6f} 0 0 0" solref="0.004 1"/>'
            )

        sec_xml, sec_sites = [], [f'      <site site="cable_elbow_anchor_{side}"/>']
        for fname, fx, fy_abs, fz, flen, _, deg_open, deg_fold, _ in SECONDARY_SPECS:
            eul_z = s * math.radians(deg_open)
            slope = math.radians(deg_fold - deg_open) / SH_SWEEP_MAX_RAD
            sec_xml.append(f"""              <body name="feather_{fname}_{side}" pos="{fx:.4f} {s * fy_abs:.4f} {fz:.4f}" euler="0 0 {eul_z:.6f}">
                <joint name="{fname}_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.00018" damping="0.0008"/>
                <inertial pos="{-0.45 * flen:.4f} 0 0" mass="0.0010" diaginertia="1.2e-6 3.5e-6 4.5e-6"/>
                <geom name="{fname}_geom_{side}" class="mech_visual" mesh="m_{fname}_{side}" material="mat_wing_brown"/>
                <site name="site_{fname}_horn_{side}" pos="+0.003 {-s * 0.008:.4f} +0.0095" size="0.0016" material="mat_brass"/>
              </body>""")
            sec_sites.append(f'      <site site="site_{fname}_horn_{side}"/>')
            eq_xml.append(
                f'    <joint name="eq_feath_{fname}_{side}" joint1="{fname}_{side}_joint" '
                f'joint2="shoulder_sweep_{side}_joint" polycoef="0 {slope:.6f} 0 0 0" solref="0.004 1"/>'
            )

        prim_xml, prim_sites = [], [f'      <site site="cable_wrist_anchor_{side}"/>']
        for fname, fx, fy_abs, fz, flen, _, deg_open, deg_fold, _ in PRIMARY_SPECS:
            eul_z = s * math.radians(deg_open)
            slope = math.radians(deg_fold - deg_open) / SH_SWEEP_MAX_RAD
            prim_xml.append(f"""                <body name="feather_{fname}_{side}" pos="{fx:.4f} {s * fy_abs:.4f} {fz:.4f}" euler="0 0 {eul_z:.6f}">
                  <joint name="{fname}_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.00018" damping="0.0008"/>
                  <inertial pos="{-0.45 * flen:.4f} 0 0" mass="0.0008" diaginertia="1e-6 3e-6 4e-6"/>
                  <geom name="{fname}_geom_{side}" class="mech_visual" mesh="m_{fname}_{side}" material="mat_wing_tip"/>
                  <site name="site_{fname}_horn_{side}" pos="+0.003 {-s * 0.008:.4f} +0.0095" size="0.0016" material="mat_brass"/>
                  <site name="site_{fname}_tip_{side}" pos="{-flen:.4f} 0 0" size="0.0010" rgba="0 0 0 0" group="3"/>
                </body>""")
            prim_sites.append(f'      <site site="site_{fname}_horn_{side}"/>')
            eq_xml.append(
                f'    <joint name="eq_feath_{fname}_{side}" joint1="{fname}_{side}_joint" '
                f'joint2="shoulder_sweep_{side}_joint" polycoef="0 {slope:.6f} 0 0 0" solref="0.004 1"/>'
            )

        el_slope = EL_FOLD_MAX_RAD / SH_SWEEP_MAX_RAD
        wr_slope = WR_FOLD_MAX_RAD / SH_SWEEP_MAX_RAD
        horn_slope = math.radians(140.0) / SH_SWEEP_MAX_RAD
        if side == "r":
            eq_xml.append('    <joint name="eq_alula_sym" joint1="alula_r_joint" joint2="alula_l_joint" polycoef="0 1.0 0 0 0" solref="0.004 1"/>')
        eq_xml.extend([
            f'    <joint name="eq_elbow_{side}" joint1="elbow_fold_{side}_joint" joint2="shoulder_sweep_{side}_joint" polycoef="0 {el_slope:.6f} 0 0 0" solref="0.004 1"/>',
            f'    <joint name="eq_wrist_{side}" joint1="wrist_fold_{side}_joint" joint2="shoulder_sweep_{side}_joint" polycoef="0 {wr_slope:.6f} 0 0 0" solref="0.004 1"/>',
            f'    <joint name="eq_servo_horn_{side}" joint1="fold_horn_{side}_joint" joint2="shoulder_sweep_{side}_joint" polycoef="0 {horn_slope:.6f} 0 0 0" solref="0.004 1"/>',
            f'    <joint name="eq_knee_horn_{side}" joint1="knee_horn_{side}_joint" joint2="knee_pitch_{side}_joint" polycoef="0 0.72 0 0 0" solref="0.004 1"/>',
            f'    <joint name="eq_toe_rear_{side}" joint1="toe_rear_{side}_joint" joint2="toe_front_{side}_joint" polycoef="0 1.0 0 0 0" solref="0.004 1"/>',
        ])

        tendon_xml.extend([
            f'    <spatial name="rod_humerus_{side}" width="0.0022" material="mat_ti"><site site="site_horn_tip_{side}"/><site site="site_hum_clevis_{side}"/></spatial>',
            f'    <spatial name="rod_elbow_{side}" width="0.0020" material="mat_ti"><site site="site_root_idler_{side}"/><site site="site_for_bellcrank_{side}"/></spatial>',
            f'    <spatial name="rod_wrist_{side}" width="0.0018" material="mat_ti"><site site="site_hum_elbow_idler_{side}"/><site site="site_hnd_bellcrank_{side}"/></spatial>',
            f'    <spatial name="dyneema_tert_fan_{side}" width="0.0012" material="mat_dyneema">\n{chr(10).join(tert_sites)}\n    </spatial>',
            f'    <spatial name="dyneema_sec_fan_{side}" width="0.0012" material="mat_dyneema">\n{chr(10).join(sec_sites)}\n    </spatial>',
            f'    <spatial name="dyneema_prim_fan_{side}" width="0.0012" material="mat_dyneema">\n{chr(10).join(prim_sites)}\n    </spatial>',
            f'    <spatial name="rod_knee_{side}" width="0.0026" material="mat_ti"><site site="site_knee_horn_{side}"/><site site="site_tibia_clevis_{side}"/></spatial>',
            f'    <spatial name="spring_ankle_{side}" width="0.0028" material="mat_lipo" stiffness="420.0" damping="1.8" springlength="0.0688"><site site="site_tibia_spring_{side}"/><site site="site_tarsus_spring_{side}"/></spatial>',
            f'    <spatial name="talon_cable_{side}" width="0.0014" material="mat_dyneema"><site site="site_tarsus_tendon_{side}"/><site site="site_toe_aft_cable_{side}"/><site site="site_toe_fwd_cable_{side}"/></spatial>',
        ])

        x_fw = x_s1 + 0.0044
        bays.append(f"""      <!-- ==================== {su} 24:1 POWERTRAIN + STAGE 1 FOLDABLE FEATHERED WING ==================== -->
      <geom name="firewall_{side}" type="box" size="0.0006 0.0190 0.0385" pos="{x_fw:.6f} {s * 0.0260:.6f} -0.0335" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
      <geom name="mount_flange_{side}" type="cylinder" size="0.0145 0.0012" euler="0 1.5707963 0" pos="{x_fw:.6f} {ym:.6f} {zm:.6f}" material="mat_alu" contype="0" conaffinity="0" group="1"/>
      <geom name="stator_{side}" type="mesh" mesh="m_motor_stator" material="mat_copper" pos="{x_s1:.6f} {ym:.6f} {zm:.6f}" contype="0" conaffinity="0" group="1"/>
      <geom name="post_mot_{side}" {_bridge(x_fw, x_s1 + 0.0046, s * 0.0420, zm, 0.0040)} material="mat_ti"/>
      <geom name="brg_lay_{side}" {_bridge(x_fw, x_s1 + 0.0030, yl, zl, 0.0042)} material="mat_alu"/>
      <geom name="brg_o2_{side}" {_bridge(x_fw, x_s2 + 0.0040, yc, zc, 0.0055)} material="mat_alu"/>
      <geom name="sh_col_{side}" type="box" size="0.0030 0.0045 0.0075" pos="{x_sh_col:.6f} {ys:.6f} -0.0055" material="mat_carbon" contype="0" conaffinity="0" group="1"/>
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
        <inertial pos="0.0035 0 0" mass="0.014" diaginertia="0.000007 0.000004 0.000004"/>
        <geom name="lay_rod_{side}" type="cylinder" size="0.0020 0.0075" euler="0 1.5707963 0" pos="{0.5 * dx_s1_s2:.6f} 0 0" material="mat_steel" contype="0" conaffinity="0" group="1"/>
        <geom name="g60_{side}" class="mech_visual" mesh="m_g60" material="mat_pom" pos="{dx_s1_s2:.6f} 0 0" euler="{q60_0:.6f} 0 0"/>
        <geom name="g10_{side}" class="mech_visual" mesh="m_g10" material="mat_steel" pos="0 0 0" euler="{q10_0:.6f} 0 0"/>
      </body>

      <body name="crank_{side}" pos="{x_crk:.6f} {yc:.6f} {zc:.6f}">
        <joint name="crank_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0.004 0 -0.008" mass="0.020" diaginertia="0.000014 0.000010 0.000010"/>
        <geom name="crk_rod_{side}" type="cylinder" size="0.0040 0.0080" euler="0 1.5707963 0" pos="{0.5 * dx_s2_crk:.6f} 0 0" material="mat_steel" contype="0" conaffinity="0" group="1"/>
        <geom name="g48_{side}" class="mech_visual" mesh="m_g48" material="mat_alu" pos="{dx_s2_crk:.6f} 0 0" euler="{q48_0:.6f} 0 0"/>
        <geom name="crk_arm_{side}" class="mech_visual" mesh="m_crank" material="mat_ti"/>
        <body name="conrod_{side}" pos="0 0 -0.020779">
          <joint name="conrod_{side}_joint" type="hinge" axis="{ax_flap}"/>
          <inertial pos="0 0 0.0325" mass="0.010" diaginertia="0.000005 0.000005 0.000001"/>
          <geom name="conrod_geom_{side}" class="mech_visual" mesh="m_conrod" material="mat_carbon"/>
        </body>
      </body>

      <body name="rocker_{side}" pos="{x_crk:.6f} {ys:.6f} {zs:.6f}">
        <joint name="rocker_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0 {s * 0.020:.3f} -0.005" mass="0.012" diaginertia="0.000016 0.000008 0.000016"/>
        <geom name="rocker_cuff_{side}" class="mech_visual" mesh="m_rocker_{side}" material="mat_alu"/>

        <body name="wing_root_{side}" pos="{x_wing_off:.4f} {s * 0.025:.4f} 0" euler="{s * 0.4799655:.6f} 0 0">
          <joint name="twist_{side}_joint" type="hinge" axis="{ax_twist}" range="-0.22 0.22" limited="true" armature="0.0005" damping="0.04"/>
          <inertial pos="0 {s * 0.015:.3f} 0" mass="0.008" diaginertia="8e-6 8e-6 8e-6"/>
          <geom name="wing_root_geom_{side}" class="mech_visual" mesh="m_root_{side}" material="mat_carbon"/>
          <geom name="wing_covert_geom_{side}" class="mech_visual" mesh="m_wing_covert_{side}" material="mat_cover_mantle"/>
          <geom name="fold_servo_{side}" class="mech_visual" mesh="m_fold_servo" pos="0.012 {s * 0.006:.4f} 0.015" material="mat_alu"/>
          <site name="site_root_idler_{side}" pos="+0.018 {s * 0.018:.4f} +0.014" size="0.0022" material="mat_ti"/>

          <body name="fold_servo_horn_{side}" pos="0.012 {s * 0.006:.4f} 0.028" euler="0 0 {-0.65 if side == 'l' else +0.65:.3f}">
            <joint name="fold_horn_{side}_joint" type="hinge" axis="{ax_aft}" armature="0.0002" damping="0.002"/>
            <inertial pos="0.015 0 0" mass="0.002" diaginertia="1.5e-6 1.5e-6 1.5e-6"/>
            <geom name="fold_horn_geom_{side}" class="mech_visual" mesh="m_servo_horn" material="mat_brass"/>
            <site name="site_horn_tip_{side}" pos="0.031 0 0" size="0.0022" material="mat_brass"/>
          </body>

          <body name="wing_humerus_{side}" pos="0 {s * 0.030:.4f} +0.001">
            <joint name="shoulder_sweep_{side}_joint" type="hinge" axis="{ax_aft}" range="0 {SH_SWEEP_MAX_RAD:.6f}" limited="true" armature="0.0012" damping="0.012"/>
            <inertial pos="-0.01 {s * 0.095:.3f} 0" mass="0.016" diaginertia="0.00010 0.00002 0.00012"/>
            <geom name="wing_hum_geom_{side}" class="mech_visual" mesh="m_humerus_{side}" material="mat_wing_brown"/>
            <geom name="wing_hum_col_{side}" type="capsule" fromto="0 0 0 -0.01 {s * 0.190:.4f} 0" size="0.011" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>
            <site name="site_hum_clevis_{side}" pos="+0.030 {s * 0.055:.4f} +0.014" size="0.0020" material="mat_ti"/>
            <site name="site_hum_elbow_idler_{side}" pos="+0.022 {s * 0.175:.4f} +0.013" size="0.0020" material="mat_ti"/>
            <site name="cable_humerus_anchor_{side}" pos="-0.008 {s * 0.012:.4f} +0.008" size="0.0018" material="mat_brass"/>
            <site name="site_elbow_{side}" pos="0 {s * 0.195:.4f} 0" size="0.0010" rgba="0 0 0 0" group="3"/>
{chr(10).join(tert_xml)}

            <body name="wing_forearm_{side}" pos="0 {s * 0.195:.4f} +0.0030">
              <joint name="elbow_fold_{side}_joint" type="hinge" axis="{ax_fwd}" range="-0.02 {EL_FOLD_MAX_RAD + 0.02:.6f}" limited="true" armature="0.0008" damping="0.008"/>
              <inertial pos="-0.01 {s * 0.090:.3f} 0" mass="0.014" diaginertia="0.00008 0.00002 0.00009"/>
              <geom name="wing_for_geom_{side}" class="mech_visual" mesh="m_forearm_{side}" material="mat_wing_tan"/>
              <geom name="wing_for_col_{side}" type="capsule" fromto="0 0 0 -0.01 {s * 0.175:.4f} 0" size="0.010" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>
              <site name="site_for_bellcrank_{side}" pos="+0.020 {s * 0.028:.4f} +0.012" size="0.0020" material="mat_ti"/>
              <site name="cable_elbow_anchor_{side}" pos="-0.008 {s * 0.006:.4f} +0.009" size="0.0018" material="mat_brass"/>
              <site name="site_wrist_{side}" pos="0 {s * 0.180:.4f} 0" size="0.0010" rgba="0 0 0 0" group="3"/>

              <body name="alula_{side}" pos="+0.024 {s * 0.145:.4f} +0.006">
                <joint name="alula_{side}_joint" type="hinge" axis="{ax_twist}" range="0 0.44" limited="true" armature="0.0002" damping="0.006"/>
                <inertial pos="0 {s * 0.025:.3f} 0" mass="0.002" diaginertia="2e-6 1.5e-6 3e-6"/>
                <geom name="alula_geom_{side}" class="mech_visual" mesh="m_alula_{side}" material="mat_wing_tan"/>
              </body>
{chr(10).join(sec_xml)}

              <body name="wing_hand_{side}" pos="0 {s * 0.180:.4f} +0.0025">
                <joint name="wrist_fold_{side}_joint" type="hinge" axis="{ax_aft}" range="-0.02 {WR_FOLD_MAX_RAD + 0.02:.6f}" limited="true" armature="0.0006" damping="0.006"/>
                <inertial pos="0 {s * 0.055:.3f} 0" mass="0.010" diaginertia="0.00004 0.000015 0.00005"/>
                <geom name="wing_hnd_geom_{side}" class="mech_visual" mesh="m_hand_{side}" material="mat_wing_brown"/>
                <geom name="wing_hnd_col_{side}" type="capsule" fromto="0 0 0 -0.02 {s * 0.195:.4f} 0" size="0.009" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>
                <site name="site_hnd_bellcrank_{side}" pos="+0.016 {s * 0.022:.4f} +0.011" size="0.0020" material="mat_ti"/>
                <site name="cable_wrist_anchor_{side}" pos="-0.008 {s * 0.005:.4f} +0.008" size="0.0018" material="mat_brass"/>
{chr(10).join(prim_xml)}
              </body>
            </body>
          </body>
        </body>
      </body>""")

        legs_xml.append(f"""      <!-- ==================== {su} MOTORIZED RAVEN LEG ASSEMBLY ==================== -->
      <geom name="abd_servo_{side}" class="mech_visual" mesh="m_leg_servo" pos="{X_HIP_POS:.4f} {s * 0.042:.4f} {Z_HIP_POS + 0.012:.4f}" euler="0 0 1.5708" material="mat_alu"/>

      <body name="hip_yoke_{side}" pos="{X_HIP_POS:.4f} {s * Y_HIP_POS:.4f} {Z_HIP_POS:.4f}">
        <joint name="hip_abd_{side}_joint" type="hinge" axis="1 0 0" range="-0.88 0.88" limited="true" armature="0.005" damping="0.18"/>
        <inertial pos="0 0 0" mass="0.018" diaginertia="1.2e-5 1.2e-5 1.2e-5"/>
        <geom name="yoke_geom_{side}" class="mech_visual" mesh="m_hip_yoke_{side}" material="mat_carbon"/>
        <geom name="hip_yoke_cover_{side}" class="mech_visual" mesh="m_hip_yoke_cover_{side}" material="mat_cover_breast"/>
        <geom name="hip_servo_geom_{side}" class="mech_visual" mesh="m_leg_servo" pos="0 {s * 0.014:.4f} 0" material="mat_alu"/>
        <geom name="knee_servo_geom_{side}" class="mech_visual" mesh="m_leg_servo" pos="-0.024 {s * 0.014:.4f} +0.016" material="mat_ti"/>

        <body name="knee_horn_{side}" pos="-0.024 {s * 0.024:.4f} +0.016">
          <joint name="knee_horn_{side}_joint" type="hinge" axis="0 1 0" armature="0.0005" damping="0.005"/>
          <inertial pos="0.012 0 0" mass="0.003" diaginertia="1.5e-6 1.5e-6 1.5e-6"/>
          <geom name="knee_horn_geom_{side}" class="mech_visual" mesh="m_leg_horn" material="mat_brass"/>
          <site name="site_knee_horn_{side}" pos="+0.024 0 0" size="0.0024" material="mat_brass"/>
        </body>

        <body name="femur_{side}" pos="0 0 0">
          <joint name="hip_yaw_{side}_joint" type="hinge" axis="0 0 1" range="-0.42 0.42" limited="true" armature="0.004" damping="0.14"/>
          <joint name="hip_pitch_{side}_joint" type="hinge" axis="0 -1 0" range="-0.55 1.85" limited="true" armature="0.008" damping="0.22"/>
          <inertial pos="0 0 {-0.5 * L1_FEMUR:.4f}" mass="0.022" diaginertia="2.5e-5 2.5e-5 8e-6"/>
          <geom name="femur_geom_{side}" class="mech_visual" mesh="m_femur_{side}" material="mat_ti"/>
          <geom name="thigh_cover_geom_{side}" class="mech_visual" mesh="m_leg_thigh_cover_{side}" material="mat_cover_breast"/>

          <body name="tibia_{side}" pos="0 0 {-L1_FEMUR:.4f}">
            <joint name="knee_pitch_{side}_joint" type="hinge" axis="0 1 0" range="0.12 2.40" limited="true" armature="0.008" damping="0.22"/>
            <inertial pos="0 0 {-0.5 * L2_TIBIA:.4f}" mass="0.018" diaginertia="2.2e-5 2.2e-5 8e-6"/>
            <geom name="tibia_geom_{side}" class="mech_visual" mesh="m_tibia_{side}" material="mat_alu"/>
            <geom name="shin_cover_geom_{side}" class="mech_visual" mesh="m_leg_shin_cover_{side}" material="mat_cover_breast"/>
            <site name="site_tibia_clevis_{side}" pos="+0.014 {s * 0.014:.4f} +0.022" size="0.0022" material="mat_ti"/>
            <site name="site_tibia_spring_{side}" pos="-0.018 0 -0.044" size="0.0022" material="mat_brass"/>

            <body name="tarsus_{side}" pos="0 0 {-L2_TIBIA:.4f}">
              <joint name="ankle_pitch_{side}_joint" type="hinge" axis="0 -1 0" range="-0.35 1.90" limited="true" armature="0.006" damping="0.16"/>
              <inertial pos="0 0 {-0.5 * L3_TARSUS:.4f}" mass="0.012" diaginertia="1.2e-5 1.2e-5 4e-6"/>
              <geom name="tarsus_geom_{side}" class="mech_visual" mesh="m_tarsus_{side}" material="mat_carbon"/>
              <geom name="tarsus_cover_geom_{side}" class="mech_visual" mesh="m_leg_tarsus_cover" material="mat_cover_tarsus"/>
              <site name="site_tarsus_spring_{side}" pos="-0.019 0 -0.014" size="0.0022" material="mat_brass"/>
              <site name="site_tarsus_tendon_{side}" pos="-0.007 0 -0.056" size="0.0018" material="mat_dyneema"/>

              <body name="foot_{side}" pos="0 0 {-L3_TARSUS:.4f}">
                <joint name="foot_roll_{side}_joint" type="hinge" axis="1 0 0" range="-0.35 0.35" limited="true" stiffness="1.2" damping="0.14" armature="0.002"/>
                <joint name="foot_pitch_{side}_joint" type="hinge" axis="0 -1 0" range="-1.10 1.10" limited="true" armature="0.004" damping="0.12"/>
                <inertial pos="+0.008 0 -0.004" mass="0.010" diaginertia="1.0e-5 1.4e-5 1.4e-5"/>
                <geom name="foot_hub_geom_{side}" class="mech_visual" mesh="m_foot_hub_{side}" material="mat_ti"/>
                <geom name="foot_heel_pad_{side}" type="capsule" fromto="-0.006 0 -0.0045 +0.016 0 -0.0045" size="0.0045" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                <site name="site_foot_touch_{side}" type="box" pos="+0.005 0 -0.005" size="0.024 0.014 0.012" rgba="0 0 0 0" group="3"/>

                <body name="toe_front_{side}" pos="+0.018 0 -0.003">
                  <joint name="toe_front_{side}_joint" type="hinge" axis="0 -1 0" range="-0.25 1.15" limited="true" armature="0.0008" damping="0.02"/>
                  <inertial pos="0.020 0 0" mass="0.003" diaginertia="2.5e-6 2.5e-6 3.5e-6"/>
                  <geom name="toe_front_geom_{side}" class="mech_visual" mesh="m_toe_front_{side}" material="mat_claw_horn"/>
                  <geom name="toe_pad_mid_{side}" type="capsule" fromto="0 0 -0.0012 +0.044 0 -0.0018" size="0.0042" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <geom name="toe_pad_in_{side}" type="capsule" fromto="0 {s*0.008:.4f} -0.0012 +0.038 {s*0.026:.4f} -0.0018" size="0.0040" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <geom name="toe_pad_out_{side}" type="capsule" fromto="0 {-s*0.008:.4f} -0.0012 +0.038 {-s*0.026:.4f} -0.0018" size="0.0040" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <site name="site_toe_fwd_cable_{side}" pos="+0.012 0 +0.002" size="0.0015" material="mat_brass"/>
                  <site name="site_toe_fwd_touch_{side}" type="box" pos="+0.022 0 -0.002" size="0.032 0.038 0.012" rgba="0 0 0 0" group="3"/>
                </body>

                <body name="toe_rear_{side}" pos="-0.016 0 -0.003">
                  <joint name="toe_rear_{side}_joint" type="hinge" axis="0 1 0" range="-0.25 1.15" limited="true" armature="0.0008" damping="0.02"/>
                  <inertial pos="-0.015 0 0" mass="0.002" diaginertia="1.5e-6 1.5e-6 1.5e-6"/>
                  <geom name="toe_rear_geom_{side}" class="mech_visual" mesh="m_toe_rear_{side}" material="mat_claw_horn"/>
                  <geom name="toe_pad_rear_{side}" type="capsule" fromto="0 0 -0.0012 -0.028 0 -0.0018" size="0.0042" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <site name="site_toe_aft_cable_{side}" pos="-0.006 0 +0.002" size="0.0015" material="mat_brass"/>
                  <site name="site_toe_aft_touch_{side}" type="box" pos="-0.014 0 -0.002" size="0.022 0.014 0.012" rgba="0 0 0 0" group="3"/>
                </body>
              </body>
            </body>
          </body>
        </body>
      </body>""")

    sx, sy, sz = spawn_pos
    xml = f"""<mujoco model="{model_name}">
  <compiler meshdir="../meshes"/>
  <include file="aquila_defaults.xml"/>

  <visual>
    <global offwidth="1280" offheight="800"/>
    <quality shadowsize="4096"/>
    <map znear="0.008" zfar="{zfar:.1f}" shadowclip="{shadowclip:.1f}"/>
  </visual>

  <asset>
    <material name="mat_wing_brown" rgba="0.34 0.22 0.12 1" specular="0.18" shininess="0.28"/>
    <material name="mat_wing_tan" rgba="0.52 0.37 0.22 1" specular="0.18" shininess="0.28"/>
    <material name="mat_wing_tip" rgba="0.23 0.16 0.10 1" specular="0.22" shininess="0.32"/>
    <material name="mat_lipo" rgba="0.90 0.72 0.10 1" specular="0.25" shininess="0.35"/>
    <material name="mat_dyneema" rgba="0.95 0.90 0.72 1" specular="0.10" shininess="0.20"/>
    <material name="mat_claw_horn" rgba="0.18 0.15 0.12 1" specular="0.35" shininess="0.45"/>
    <material name="mat_beak_gold" rgba="0.82 0.62 0.14 1" specular="0.35" shininess="0.40"/>
    <material name="mat_head_gold" rgba="0.58 0.41 0.16 1" specular="0.22" shininess="0.32"/>
    <material name="mat_cover_mantle" rgba="0.24 0.16 0.10 1" specular="0.16" shininess="0.26"/>
    <material name="mat_cover_breast" rgba="0.34 0.22 0.13 1" specular="0.14" shininess="0.22"/>
    <material name="mat_cover_nape" rgba="0.62 0.44 0.17 1" specular="0.22" shininess="0.30"/>
    <material name="mat_cover_cere" rgba="0.88 0.68 0.12 1" specular="0.38" shininess="0.45"/>
    <material name="mat_cover_beak_tip" rgba="0.20 0.18 0.17 1" specular="0.45" shininess="0.55"/>
    <material name="mat_cover_iris" rgba="0.82 0.56 0.10 1" specular="0.55" shininess="0.70"/>
    <material name="mat_cover_tarsus" rgba="0.78 0.60 0.20 1" specular="0.25" shininess="0.35"/>
    <material name="mat_wire_red" rgba="0.82 0.12 0.10 1"/>
    <material name="mat_wire_blk" rgba="0.10 0.10 0.12 1"/>
{world_assets}
{chr(10).join(mesh_assets)}
  </asset>

  <worldbody>
{world_body}

    <!-- Combined 0.950 kg Eagle: starts upright on RAVEN feet -->
    <body name="airframe" pos="{sx:.3f} {sy:.3f} {sz:.3f}">
      <joint name="root_freejoint" type="free" damping="0.01"/>
      <inertial pos="+0.021 0 -0.032" mass="0.282" diaginertia="0.0160 0.0214 0.0274"/>
      <geom name="chassis_geom" class="mech_visual" mesh="m_torso" material="mat_carbon"/>
      <geom name="body_mantle_cover" class="mech_visual" mesh="m_body_mantle" material="mat_cover_mantle"/>
      <geom name="body_breast_cover" class="mech_visual" mesh="m_body_breast" material="mat_cover_breast"/>
      <geom name="belly_bump_col" type="capsule" fromto="-0.08 0 -0.068 +0.10 0 -0.055" size="0.022" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>
      <geom name="spine_col" type="capsule" fromto="-0.155 0 -0.002 +0.175 0 +0.012" size="0.017" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>
      <geom name="chest_col" type="capsule" fromto="+0.080 0 -0.064 +0.170 0 +0.010" size="0.019" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>

      <!-- Onboard IMU, GNSS/Mag/Baro Stack, Belly LiDAR/OptFlow & Nose Pitot Probe -->
      <site name="site_imu" pos="-0.013 0 -0.028" size="0.003" rgba="0 0 0 0" group="3"/>
      <geom name="sensor_gps_imu_board" type="box" size="0.014 0.014 0.003" pos="+0.030 0 +0.022" material="mat_ti" contype="0" conaffinity="0" group="1"/>
      <site name="site_gps" pos="+0.030 0 +0.026" size="0.002" rgba="0 0 0 0" group="3"/>
      <geom name="sensor_pitot_tube" type="capsule" fromto="+0.145 0 -0.018 +0.169 0 -0.019" size="0.0014" material="mat_alu" contype="0" conaffinity="0" group="1"/>
      <geom name="sensor_pitot_tip" type="sphere" size="0.0018" pos="+0.170 0 -0.019" material="mat_wire_red" contype="0" conaffinity="0" group="1"/>
      <site name="site_pitot" pos="+0.170 0 -0.019" size="0.002" rgba="0 0 0 0" group="3"/>
      <geom name="sensor_lidar_belly_pod" type="cylinder" size="0.004 0.0015" pos="+0.052 0 -0.088" material="mat_cover_breast" contype="0" conaffinity="0" group="1"/>
      <geom name="sensor_lidar_belly_lens" type="cylinder" size="0.0025 0.0010" pos="+0.052 0 -0.0892" material="mat_claw_horn" contype="0" conaffinity="0" group="1"/>
      <site name="site_lidar_agl" pos="+0.052 0 -0.099" quat="0 1 0 0" size="0.002" rgba="0 0 0 0" group="3"/>
      <site name="site_optflow" pos="+0.052 0 -0.099" size="0.002" rgba="0 0 0 0" group="3"/>
      <site name="esc_pad_pos" pos="+0.018 +0.006 -0.014" size="0.002"/>
      <site name="esc_pad_neg" pos="+0.018 -0.006 -0.014" size="0.002"/>
      <site name="cable_loop_pos" pos="+0.004 +0.008 -0.024" size="0.002"/>
      <site name="cable_loop_neg" pos="+0.004 -0.008 -0.024" size="0.002"/>

      <!-- Sliding 145 g 3S LiPo Battery Pack (mounted cleanly behind 24:1 gearboxes with zero intersection) -->
      <body name="battery_3s" pos="-0.044 0 -0.036">
        <joint name="battery_slide_joint" type="slide" axis="1 0 0" range="-0.014 0.014" limited="true" damping="2.0"/>
        <inertial pos="0 0 0" mass="0.145" diaginertia="0.00010 0.00012 0.00012"/>
        <geom name="lipo_geom" class="mech_visual" mesh="m_battery" material="mat_lipo"/>
        <site name="bat_xt60_pos" pos="+0.036 +0.006 +0.006" size="0.002"/>
        <site name="bat_xt60_neg" pos="+0.036 -0.006 +0.006" size="0.002"/>
      </body>

      <!-- 2-DOF Horizon-Stabilized Raptor Head + Beak + Nose FPV Camera Anchor -->
      <body name="head_neck" pos="+0.178 0 +0.012">
        <joint name="head_pan_joint" type="hinge" axis="0 0 1" range="-0.60 0.60" limited="true" damping="0.02"/>
        <joint name="head_tilt_joint" type="hinge" axis="0 -1 0" range="-0.48 0.48" limited="true" damping="0.02"/>
        <inertial pos="+0.018 0 0" mass="0.018" diaginertia="8e-6 8e-6 8e-6"/>
        <geom name="head_geom" class="mech_visual" mesh="m_head" material="mat_head_gold"/>
        <geom name="neck_collar_cover" class="mech_visual" mesh="m_neck_collar" material="mat_cover_nape"/>
        <geom name="brow_cover" class="mech_visual" mesh="m_brow" material="mat_cover_nape"/>
        <geom name="cere_cover" class="mech_visual" mesh="m_cere" material="mat_cover_cere"/>
        <geom name="beak_geom" class="mech_visual" mesh="m_beak" material="mat_cover_beak_tip"/>
        <geom name="head_col" type="capsule" fromto="-0.010 0 +0.003 +0.056 0 -0.003" size="0.015" rgba="0 0 0 0" group="3" contype="0" conaffinity="2"/>
        <geom name="eye_iris_l" type="sphere" size="0.0062" pos="+0.021 +0.014 +0.008" material="mat_cover_iris" contype="0" conaffinity="0" group="1"/>
        <geom name="eye_iris_r" type="sphere" size="0.0062" pos="+0.021 -0.014 +0.008" material="mat_cover_iris" contype="0" conaffinity="0" group="1"/>
        <geom name="eye_l" type="sphere" size="0.0044" pos="+0.0215 +0.0160 +0.0082" material="mat_claw_horn" contype="0" conaffinity="0" group="1"/>
        <geom name="eye_r" type="sphere" size="0.0044" pos="+0.0215 -0.0160 +0.0082" material="mat_claw_horn" contype="0" conaffinity="0" group="1"/>
        <site name="site_fpv_cam" pos="+0.055 0 +0.020" size="0.001" rgba="0 0 0 0" group="3"/>
        <camera name="nose_fpv_cam" pos="+0.048 0 +0.015" xyaxes="0 -1 0 0.14 0 0.99" fovy="68"/>
        <camera name="eagle_eye_cam" pos="+0.042 0 +0.017" xyaxes="0 -1 0 0.16 0 0.987" fovy="76"/>
        <geom name="sensor_head_cam_lens" type="sphere" size="0.0020" pos="+0.039 0 +0.011" material="mat_claw_horn" contype="0" conaffinity="0" group="1"/>
        <geom name="sensor_head_lidar_pod" type="box" size="0.0032 0.004 0.0015" pos="+0.036 0 -0.0045" material="mat_head_gold" contype="0" conaffinity="0" group="1"/>
{chr(10).join(depth_grid_sites)}
      </body>

      <!-- Visible Twin Rear Micro-Servos + Brass Horns Driving Tail Pitch & Roll Pushrods -->
      <geom name="tail_servo_p" class="mech_visual" mesh="m_tail_servo" pos="-0.228 +0.014 +0.006" material="mat_alu"/>
      <geom name="tail_servo_r" class="mech_visual" mesh="m_tail_servo" pos="-0.228 -0.014 +0.006" material="mat_ti"/>
      <body name="tail_horn_p" pos="-0.228 +0.020 +0.006">
        <joint name="tail_horn_p_joint" type="hinge" axis="0 -1 0" armature="0.0001" damping="0.001"/>
        <inertial pos="0 0 0.008" mass="0.001" diaginertia="1e-6 1e-6 1e-6"/>
        <geom name="tail_horn_p_geom" class="mech_visual" mesh="m_tail_horn" material="mat_brass"/>
        <site name="site_tail_horn_p" pos="0 0 +0.016" size="0.0018" material="mat_brass"/>
      </body>
      <body name="tail_horn_r" pos="-0.228 -0.020 +0.006">
        <joint name="tail_horn_r_joint" type="hinge" axis="0 -1 0" armature="0.0001" damping="0.001"/>
        <inertial pos="0 0 0.008" mass="0.001" diaginertia="1e-6 1e-6 1e-6"/>
        <geom name="tail_horn_r_geom" class="mech_visual" mesh="m_tail_horn" material="mat_brass"/>
        <site name="site_tail_horn_r" pos="0 0 +0.016" size="0.0018" material="mat_brass"/>
      </body>

      <!-- 4-DOF Active Raptor Fan Tail (Pitch, Yaw, Roll/Bank-Twist, Symmetrical 5-Feather Fan Spread) -->
      <body name="tail_gimbal" pos="-0.275 0 -0.002">
        <joint name="tail_roll_joint" type="hinge" axis="1 0 0" range="-0.65 0.65" limited="true" armature="0.0008" damping="0.02"/>
        <joint name="tail_pitch_joint" type="hinge" axis="0 -1 0" range="-0.55 0.55" limited="true" armature="0.0010" damping="0.03"/>
        <joint name="tail_yaw_joint" type="hinge" axis="0 0 1" range="-0.45 0.45" limited="true" armature="0.0010" damping="0.03"/>
        <inertial pos="-0.05 0 0" mass="0.013" diaginertia="3.5e-5 3.5e-5 7e-5"/>
        <geom name="tail_hub_geom" class="mech_visual" mesh="m_tail_hub" material="mat_carbon"/>
        <geom name="tail_covert_geom" class="mech_visual" mesh="m_tail_covert" material="mat_cover_mantle"/>
        <site name="site_tail_pitch_clevis" pos="-0.002 +0.014 +0.012" size="0.0018" material="mat_ti"/>
        <site name="site_tail_roll_clevis" pos="-0.002 -0.014 +0.012" size="0.0018" material="mat_ti"/>
{chr(10).join(tail_bodies)}
      </body>

{chr(10).join(bays)}

{chr(10).join(legs_xml)}
    </body>
  </worldbody>

  <tendon>
{chr(10).join(tendon_xml)}
  </tendon>

  <equality>
{chr(10).join(eq_xml)}
{extra_equality}
  </equality>

  <actuator>
    <!-- Pilot / UI Command Inputs (0..4) -->
    <general name="Walk_Flap_Cmd (0..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>
    <general name="Turn_Steer (-1..+1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="-1 1"/>
    <general name="Climb_Dive (-1..+1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="-1 1"/>
    <general name="{wind_actuator_label}" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="{wind_ctrl_range}"/>
    <general name="SlowMo (0.05..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0.05 1.0"/>

    <!-- Physical Servo Actuators (5..30) -->
    <position name="Battery_CG_m (-14..+14mm)" joint="battery_slide_joint" kp="1600" kv="32" ctrllimited="true" ctrlrange="-0.014 0.014"/>
    <position name="Wing_Fold_L (0..1.43rad)" joint="shoulder_sweep_l_joint" kp="56.0" kv="0.85" ctrllimited="true" ctrlrange="0 {SH_SWEEP_MAX_RAD:.6f}"/>
    <position name="Root_Twist_L" joint="twist_l_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.22 0.22"/>
    <position name="Root_Twist_R" joint="twist_r_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.22 0.22"/>
    <position name="Alula_Slot" joint="alula_l_joint" kp="3.5" kv="0.25" ctrllimited="true" ctrlrange="0 0.44"/>
    <position name="Tail_Pitch" joint="tail_pitch_joint" kp="4.5" kv="0.30" ctrllimited="true" ctrlrange="-0.55 0.55"/>
    <position name="Tail_Yaw" joint="tail_yaw_joint" kp="4.0" kv="0.25" ctrllimited="true" ctrlrange="-0.45 0.45"/>
    <position name="Tail_Spread" joint="tail_t_l3_joint" kp="3.0" kv="0.20" ctrllimited="true" ctrlrange="-0.10 0.55"/>
    <position name="Head_Pan" joint="head_pan_joint" kp="2.5" kv="0.18" ctrllimited="true" ctrlrange="-0.60 0.60"/>
    <position name="Head_Tilt" joint="head_tilt_joint" kp="2.5" kv="0.18" ctrllimited="true" ctrlrange="-0.48 0.48"/>
    <position name="Hip_Abd_L" joint="hip_abd_l_joint" kp="64.0" kv="3.6" ctrllimited="true" ctrlrange="-0.85 0.85"/>
    <position name="Hip_Abd_R" joint="hip_abd_r_joint" kp="64.0" kv="3.6" ctrllimited="true" ctrlrange="-0.85 0.85"/>
    <position name="Hip_Pitch_L" joint="hip_pitch_l_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="-0.55 1.85"/>
    <position name="Hip_Pitch_R" joint="hip_pitch_r_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="-0.55 1.85"/>
    <position name="Knee_Pitch_L" joint="knee_pitch_l_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="0.12 2.40"/>
    <position name="Knee_Pitch_R" joint="knee_pitch_r_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="0.12 2.40"/>
    <position name="Ankle_Pitch_L" joint="ankle_pitch_l_joint" kp="60.0" kv="3.0" ctrllimited="true" ctrlrange="-0.35 1.90"/>
    <position name="Ankle_Pitch_R" joint="ankle_pitch_r_joint" kp="60.0" kv="3.0" ctrllimited="true" ctrlrange="-0.35 1.90"/>
    <position name="Foot_Pitch_L" joint="foot_pitch_l_joint" kp="28.0" kv="2.0" ctrllimited="true" ctrlrange="-1.10 1.10"/>
    <position name="Foot_Pitch_R" joint="foot_pitch_r_joint" kp="28.0" kv="2.0" ctrllimited="true" ctrlrange="-1.10 1.10"/>
    <position name="Talon_Grip_L" joint="toe_front_l_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.20 1.10"/>
    <position name="Talon_Grip_R" joint="toe_front_r_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.20 1.10"/>
    <position name="Hip_Yaw_L" joint="hip_yaw_l_joint" kp="36.0" kv="2.2" ctrllimited="true" ctrlrange="-0.40 0.40"/>
    <position name="Hip_Yaw_R" joint="hip_yaw_r_joint" kp="36.0" kv="2.2" ctrllimited="true" ctrlrange="-0.40 0.40"/>
    <position name="Tail_Roll" joint="tail_roll_joint" kp="5.5" kv="0.28" ctrllimited="true" ctrlrange="-0.65 0.65"/>
    <position name="Wing_Fold_R (0..1.43rad)" joint="shoulder_sweep_r_joint" kp="56.0" kv="0.85" ctrllimited="true" ctrlrange="0 {SH_SWEEP_MAX_RAD:.6f}"/>
  </actuator>

  <sensor>
    <gyro name="imu_gyro" site="site_imu" noise="0.002"/>
    <accelerometer name="imu_accel" site="site_imu" noise="0.03"/>
    <touch name="touch_foot_l" site="site_foot_touch_l"/>
    <touch name="touch_toe_fwd_l" site="site_toe_fwd_touch_l"/>
    <touch name="touch_toe_aft_l" site="site_toe_aft_touch_l"/>
    <touch name="touch_foot_r" site="site_foot_touch_r"/>
    <touch name="touch_toe_fwd_r" site="site_toe_fwd_touch_r"/>
    <touch name="touch_toe_aft_r" site="site_toe_aft_touch_r"/>
    <!-- Real Physical Mounted Navigation, Terrain LiDAR, Pitot, Encoders & Torque Sensors -->
    <magnetometer name="mag_field" site="site_imu" noise="0.008"/>
    <velocimeter name="pitot_vel" site="site_pitot" noise="0.04"/>
    <velocimeter name="optflow_vel" site="site_optflow" noise="0.03"/>
    <framepos name="gnss_pos" objtype="site" objname="site_gps" noise="0.35"/>
    <framelinvel name="gnss_vel" objtype="site" objname="site_gps" noise="0.08"/>
    <framepos name="baro_pos" objtype="site" objname="site_imu" noise="0.08"/>
    <rangefinder name="lidar_agl" site="site_lidar_agl" cutoff="160.0" noise="0.015"/>
{chr(10).join(depth_grid_sensors)}
    <!-- 14-bit Magnetic Joint Encoders & Velocimeters -->
    <jointpos name="enc_crk_l" joint="crank_l_joint" noise="0.0005"/>
    <jointpos name="enc_crk_r" joint="crank_r_joint" noise="0.0005"/>
    <jointvel name="enc_crk_vel_l" joint="crank_l_joint" noise="0.005"/>
    <jointvel name="enc_crk_vel_r" joint="crank_r_joint" noise="0.005"/>
    <jointpos name="enc_rck_l" joint="rocker_l_joint" noise="0.0005"/>
    <jointpos name="enc_rck_r" joint="rocker_r_joint" noise="0.0005"/>
    <jointvel name="enc_rck_vel_l" joint="rocker_l_joint" noise="0.005"/>
    <jointvel name="enc_rck_vel_r" joint="rocker_r_joint" noise="0.005"/>
    <jointpos name="enc_sh_l" joint="shoulder_sweep_l_joint" noise="0.0005"/>
    <jointpos name="enc_sh_r" joint="shoulder_sweep_r_joint" noise="0.0005"/>
    <jointpos name="enc_tw_l" joint="twist_l_joint" noise="0.0005"/>
    <jointpos name="enc_tw_r" joint="twist_r_joint" noise="0.0005"/>
    <jointpos name="enc_al_l" joint="alula_l_joint" noise="0.0005"/>
    <jointpos name="enc_bat" joint="battery_slide_joint" noise="0.0002"/>
    <jointpos name="enc_tail_p" joint="tail_pitch_joint" noise="0.0005"/>
    <jointpos name="enc_tail_y" joint="tail_yaw_joint" noise="0.0005"/>
    <jointpos name="enc_tail_r" joint="tail_roll_joint" noise="0.0005"/>
    <jointpos name="enc_tail_s" joint="tail_t_l3_joint" noise="0.0005"/>
    <jointpos name="enc_head_pan" joint="head_pan_joint" noise="0.0005"/>
    <jointpos name="enc_head_tilt" joint="head_tilt_joint" noise="0.0005"/>
    <jointpos name="enc_hip_pitch_l" joint="hip_pitch_l_joint" noise="0.0005"/>
    <jointpos name="enc_hip_pitch_r" joint="hip_pitch_r_joint" noise="0.0005"/>
    <jointpos name="enc_knee_pitch_l" joint="knee_pitch_l_joint" noise="0.0005"/>
    <jointpos name="enc_knee_pitch_r" joint="knee_pitch_r_joint" noise="0.0005"/>
    <jointpos name="enc_ankle_pitch_l" joint="ankle_pitch_l_joint" noise="0.0005"/>
    <jointpos name="enc_ankle_pitch_r" joint="ankle_pitch_r_joint" noise="0.0005"/>
    <jointpos name="enc_foot_pitch_l" joint="foot_pitch_l_joint" noise="0.0005"/>
    <jointpos name="enc_foot_pitch_r" joint="foot_pitch_r_joint" noise="0.0005"/>
    <!-- Servo Torque Sensors -->
    <actuatorfrc name="load_wing_fold_l" actuator="Wing_Fold_L (0..1.43rad)" noise="0.01"/>
    <actuatorfrc name="load_wing_fold_r" actuator="Wing_Fold_R (0..1.43rad)" noise="0.01"/>
    <actuatorfrc name="load_hip_pitch_l" actuator="Hip_Pitch_L" noise="0.02"/>
    <actuatorfrc name="load_hip_pitch_r" actuator="Hip_Pitch_R" noise="0.02"/>
    <actuatorfrc name="load_knee_pitch_l" actuator="Knee_Pitch_L" noise="0.02"/>
    <actuatorfrc name="load_knee_pitch_r" actuator="Knee_Pitch_R" noise="0.02"/>
  </sensor>
</mujoco>
"""
    out_path.write_text(xml, encoding="utf-8")
    return out_path


def write_stage3_integrated_mjcf(mjcf_out: Path | None = None) -> Path:
    """
    Generate modular Stage 3 MJCF `stage3_integrated_bird.xml` inside a clean flat 50m x 50m lab floor,
    combining Stage 1 folding feathered wings + Stage 2 motorized RAVEN legs + M1 24:1 drivetrain +
    sliding 145g 3S LiPo + 2-DOF head + 4-DOF fan tail.
    """
    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "stage3_integrated_bird.xml")
    world_assets = """    <texture name="tex_floor" type="2d" builtin="checker" rgb1="0.24 0.26 0.30" rgb2="0.19 0.21 0.25" width="256" height="256" mark="edge" markrgb="0.38 0.45 0.54"/>
    <material name="mat_lab_floor" texture="tex_floor" texrepeat="30 30" reflectance="0.12" specular="0.2"/>"""
    world_body = """    <light pos="4.0 -4.0 8.0" dir="-0.35 0.45 -0.82" diffuse="0.96 0.96 0.96" castshadow="true"/>
    <light pos="-3.0 3.0 6.0" dir="0.35 -0.45 -0.75" diffuse="0.38 0.38 0.42" castshadow="false"/>
    <!-- Spacious 50m x 50m Flat Lab Floor with visual distance lanes & clean runway clearance -->
    <geom name="floor" type="plane" size="25 25 0.1" pos="0 0 0" material="mat_lab_floor" friction="1.8 0.02 0.01" contype="3" conaffinity="3"/>"""
    return assemble_integrated_eagle_mjcf(
        model_name="stage3_integrated_bird",
        mjcf_out=out_path,
        world_assets=world_assets,
        world_body=world_body,
        spawn_pos=(0.0, 0.0, 0.286),
        zfar=180.0,
        shadowclip=4.0,
        wind_actuator_label="Lab_Wind_mps (0..12)",
        wind_ctrl_range="0 12",
    )


if __name__ == "__main__":
    meshes = build_all_stage3_meshes()
    print(f"Stage 3 integrated meshes ready: {len(meshes)} files")
    mjcf = write_stage3_integrated_mjcf()
    print(f"Generated Stage 3 integrated MJCF: {mjcf}")
