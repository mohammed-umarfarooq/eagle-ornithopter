"""
Stage 2 Parametric CAD & MJCF Builder: Standalone Motorized EPFL *RAVEN*-Style Bipedal Walking Legs Bench.
Generates watertight .obj meshes in MuJoCo frame (+X Fwd, +Y Left, +Z Up) inside
`aquila_sim_v2/assembly/meshes/raven_legs/` and writes `stage2_legs_bench.xml`.

Zero fake CoM thrusters: the full 0.950 kg chassis rests cleanly on 4-toe splayed eagle talon pads
with 100% free 6-DOF ground contact driven purely by visible hip pitch/abduction servos, pelvis-mounted
knee actuators + titanium thigh pushrods, elastic ankle catapult springs, and active talon grip tendons.
"""
from __future__ import annotations

import math
from pathlib import Path

from .build_m1_drivetrain_cad import ASSEMBLY_DIR, _box, _cylinder_yz, _write_obj

LEGS_MESH_DIR = ASSEMBLY_DIR / "meshes" / "raven_legs"

L1_FEMUR = 0.072
L2_TIBIA = 0.092
L3_TARSUS = 0.068

# Default calm standing posture angles (rad) putting talon bottoms flat on Z=0 at torso Z=0.229 m
STAND_HIP_PITCH = 0.58
STAND_KNEE_PITCH = 1.14
STAND_ANKLE_PITCH = 0.62
STAND_FOOT_PITCH = -0.06


def _cylinder_z(
    x: float,
    y: float,
    z0: float,
    z1: float,
    r: float,
    segs: int = 18,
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
    c0, c1 = len(v), len(v) + 1
    v.extend([(x, y, z0), (x, y, z1)])
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1 = base + 2 * i, base + 2 * i + 1
        b0, b1 = base + 2 * j, base + 2 * j + 1
        f.extend([(a0, b0, b1, a1), (c0, a0, b0), (c1, b1, a1)])
    return v, f


def _cylinder_y(
    x: float,
    y0: float,
    y1: float,
    z: float,
    r: float,
    segs: int = 20,
    verts: list | None = None,
    faces: list | None = None,
) -> tuple[list, list]:
    """Closed solid cylinder along Y axis (for lateral joint servo drums & hinges)."""
    v = verts if verts is not None else []
    f = faces if faces is not None else []
    base = len(v)
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        px, pz = x + r * math.cos(a), z + r * math.sin(a)
        v.append((px, y0, pz))
        v.append((px, y1, pz))
    c0, c1 = len(v), len(v) + 1
    v.extend([(x, y0, z), (x, y1, z)])
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1 = base + 2 * i, base + 2 * i + 1
        b0, b1 = base + 2 * j, base + 2 * j + 1
        f.extend([(a0, a1, b1, b0), (c0, b0, a0), (c1, a1, b1)])
    return v, f


def _strut_between(
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    r: float,
    segs: int,
    v: list,
    f: list,
) -> None:
    """Generic circular/octagonal strut cylinder between any two 3D points."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    length = math.sqrt(dx * dx + dy * dy + dz * dz)
    if length < 1e-6:
        return
    ux, uy, uz = dx / length, dy / length, dz / length
    ref = (1.0, 0.0, 0.0) if abs(ux) < 0.8 else (0.0, 0.0, 1.0)
    # Tangent 1 = u x ref
    t1x = uy * ref[2] - uz * ref[1]
    t1y = uz * ref[0] - ux * ref[2]
    t1z = ux * ref[1] - uy * ref[0]
    n1 = math.sqrt(t1x * t1x + t1y * t1y + t1z * t1z)
    t1x, t1y, t1z = t1x / n1, t1y / n1, t1z / n1
    # Tangent 2 = u x t1
    t2x = uy * t1z - uz * t1y
    t2y = uz * t1x - ux * t1z
    t2z = ux * t1y - uy * t1x

    base = len(v)
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = r * math.cos(a), r * math.sin(a)
        ox = ca * t1x + sa * t2x
        oy = ca * t1y + sa * t2y
        oz = ca * t1z + sa * t2z
        v.append((x0 + ox, y0 + oy, z0 + oz))
        v.append((x1 + ox, y1 + oy, z1 + oz))
    c0, c1 = len(v), len(v) + 1
    v.extend([(x0, y0, z0), (x1, y1, z1)])
    for i in range(segs):
        j = (i + 1) % segs
        a0, a1 = base + 2 * i, base + 2 * i + 1
        b0, b1 = base + 2 * j, base + 2 * j + 1
        f.extend([(a0, b0, b1, a1), (c0, b0, a0), (c1, a1, b1)])


def _build_claw_toe_mesh(path: Path, points: list[tuple[tuple[float, float, float], float]]) -> None:
    """Sweep tapering curved dark-horn eagle talon toe along points=[(xyz, radius), ...]."""
    v: list[tuple[float, float, float]] = []
    f: list[tuple[int, ...]] = []
    for i in range(len(points) - 1):
        p0, r0 = points[i]
        p1, r1 = points[i + 1]
        _strut_between(p0, p1, 0.5 * (r0 + r1), 10, v, f)
    _write_obj(path, v, f)


def build_all_stage2_leg_meshes() -> dict[str, Path]:
    """Generate clean, non-black parametric CAD meshes for Stage 2 RAVEN bipedal legs bench."""
    out: dict[str, Path] = {}
    LEGS_MESH_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Test Chassis Pelvis Frame & 3S LiPo Payload Mount (0.950 kg target body!)
    v_ch, f_ch = [], []
    # Main dorsal carbon spine & pelvis crossbar
    _box(-0.145, +0.135, -0.022, +0.022, +0.016, +0.036, v_ch, f_ch)
    _box(-0.028, +0.022, -0.052, +0.052, -0.024, +0.018, v_ch, f_ch)
    # Tapered aluminum nose probe indicator (+X forward) & aft stub tail bar
    _cylinder_yz(+0.135, +0.205, 0.014, 0.0, +0.024, 16, v_ch, f_ch)
    _box(-0.220, -0.145, -0.010, +0.010, +0.020, +0.030, v_ch, f_ch)
    p_ch = LEGS_MESH_DIR / "raven_chassis_frame.obj"
    _write_obj(p_ch, v_ch, f_ch)
    out[p_ch.name] = p_ch

    # 2. Visible 3S 1300mAh LiPo Payload Block (yellow pack mounted centrally over hips)
    v_bat, f_bat = [], []
    _box(-0.038, +0.038, -0.018, +0.018, -0.012, +0.012, v_bat, f_bat)
    p_bat = LEGS_MESH_DIR / "payload_lipo_3s.obj"
    _write_obj(p_bat, v_bat, f_bat)
    out[p_bat.name] = p_bat

    # 3. Brushless Pancake Servo Drum & Brass Output Horn (reused at hip/knee/ankle actuators!)
    v_srv, f_srv = [], []
    _cylinder_y(0.0, -0.011, +0.011, 0.0, 0.0155, 24, v_srv, f_srv)
    _cylinder_y(0.0, -0.013, +0.013, 0.0, 0.0085, 18, v_srv, f_srv)
    p_srv = LEGS_MESH_DIR / "leg_servo_drum.obj"
    _write_obj(p_srv, v_srv, f_srv)
    out[p_srv.name] = p_srv

    v_hrn, f_hrn = [], []
    _cylinder_y(0.0, -0.003, +0.003, 0.0, 0.0065, 16, v_hrn, f_hrn)
    _box(-0.004, +0.028, -0.003, +0.003, -0.004, +0.004, v_hrn, f_hrn)
    _cylinder_y(+0.025, -0.004, +0.004, 0.0, 0.0035, 12, v_hrn, f_hrn)
    p_hrn = LEGS_MESH_DIR / "leg_servo_horn.obj"
    _write_obj(p_hrn, v_hrn, f_hrn)
    out[p_hrn.name] = p_hrn

    # 4. Left & Right RAVEN Segment Links + Splayed 3-Front + 1-Rear Eagle Talon Claws
    for side, s in [("L", +1.0), ("R", -1.0)]:
        # Hip Abduction Yoke Block (holds Hip Pitch Servo + Pelvis-Mounted Knee Servo!)
        v_abd, f_abd = [], []
        _box(-0.024, +0.020, -0.010, +0.010, -0.012, +0.018, v_abd, f_abd)
        # Forward abduction hinge lug & outer knee servo boss
        _cylinder_yz(-0.016, +0.018, 0.009, 0.0, 0.010, 16, v_abd, f_abd)
        _cylinder_y(0.0, -0.012, +0.012, 0.0, 0.014, 20, v_abd, f_abd)
        p_abd = LEGS_MESH_DIR / f"hip_yoke_{side}.obj"
        _write_obj(p_abd, v_abd, f_abd)
        out[p_abd.name] = p_abd

        # Femur Thigh Strut (0 -> -L1_FEMUR along Z) with parallel twin cheeks & knee pin clevis
        v_fem, f_fem = [], []
        for sy_c in (-0.0085, +0.0085):
            _strut_between((0.0, sy_c, 0.0), (0.0, sy_c, -L1_FEMUR), 0.0048, 14, v_fem, f_fem)
        _cylinder_y(0.0, -0.012, +0.012, 0.0, 0.0085, 16, v_fem, f_fem)
        _cylinder_y(0.0, -0.012, +0.012, -L1_FEMUR, 0.0072, 16, v_fem, f_fem)
        p_fem = LEGS_MESH_DIR / f"femur_{side}.obj"
        _write_obj(p_fem, v_fem, f_fem)
        out[p_fem.name] = p_fem

        # Tibia Shank Strut (0 -> -L2_TIBIA along Z) + Top Knee Pushrod Bellcrank Arm (+X/+Z lever) + Hock Boss
        v_tib, f_tib = [], []
        _strut_between((0.0, 0.0, +0.012), (0.0, 0.0, -L2_TIBIA), 0.0055, 16, v_tib, f_tib)
        # Knee pushrod horn jutting slightly up/fwd (+0.022 in Z, +0.014 in X)
        _strut_between((0.0, 0.0, 0.0), (+0.014, s * 0.014, +0.022), 0.0038, 12, v_tib, f_tib)
        # Hock spring anchor stud on back of tibia (-0.016 in X, -0.042 in Z)
        _strut_between((0.0, 0.0, -0.040), (-0.018, 0.0, -0.044), 0.0036, 12, v_tib, f_tib)
        _cylinder_y(0.0, -0.010, +0.010, -L2_TIBIA, 0.0070, 16, v_tib, f_tib)
        p_tib = LEGS_MESH_DIR / f"tibia_{side}.obj"
        _write_obj(p_tib, v_tib, f_tib)
        out[p_tib.name] = p_tib

        # Tarsus (0 -> -L3_TARSUS along Z) + Rear Elastic Catapult Spur + Ankle Spring Sleeve
        v_tar, f_tar = [], []
        _strut_between((0.0, 0.0, 0.0), (0.0, 0.0, -L3_TARSUS), 0.0046, 16, v_tar, f_tar)
        # Aft ankle spring bellcrank horn (-0.018 in X, -0.016 in Z)
        _strut_between((0.0, 0.0, 0.0), (-0.019, 0.0, -0.014), 0.0038, 12, v_tar, f_tar)
        # Carbon ankle heel block & distal talon axle
        _cylinder_y(0.0, -0.012, +0.012, -L3_TARSUS, 0.0062, 16, v_tar, f_tar)
        p_tar = LEGS_MESH_DIR / f"tarsus_{side}.obj"
        _write_obj(p_tar, v_tar, f_tar)
        out[p_tar.name] = p_tar

        # Wide Tripod Eagle Metatarsal Foot Bridge (anchors D2/D3/D4 fwd toes & D1 rear hallux)
        v_ft, f_ft = [], []
        _box(-0.014, +0.016, -0.012, +0.012, -0.006, +0.004, v_ft, f_ft)
        # Three splayed front knuckle sockets
        _strut_between((+0.010, 0.0, -0.002), (+0.022, 0.0, -0.003), 0.0042, 12, v_ft, f_ft)
        _strut_between((+0.006, 0.0, -0.002), (+0.018, s * 0.014, -0.003), 0.0038, 12, v_ft, f_ft)
        _strut_between((+0.006, 0.0, -0.002), (+0.018, -s * 0.014, -0.003), 0.0038, 12, v_ft, f_ft)
        # Rear hallux socket
        _strut_between((-0.010, 0.0, -0.002), (-0.018, -s * 0.003, -0.003), 0.0040, 12, v_ft, f_ft)
        p_ft = LEGS_MESH_DIR / f"foot_hub_{side}.obj"
        _write_obj(p_ft, v_ft, f_ft)
        out[p_ft.name] = p_ft

        # Articulated Front 3-Toe Claw Group (D2 inner +26°, D3 middle 0°, D4 outer -26°; dark horn talons!)
        v_tf, f_tf = [], []
        for ang_deg, toe_len in [(+26.0 * s, 0.044), (0.0, 0.052), (-26.0 * s, 0.044)]:
            ang = math.radians(ang_deg)
            ca, sa = math.cos(ang), math.sin(ang)
            pts = [
                ((0.0, sa * 0.008, 0.0), 0.0036),
                ((0.55 * toe_len * ca, 0.55 * toe_len * sa, -0.001), 0.0034),
                ((0.88 * toe_len * ca, 0.88 * toe_len * sa, -0.0025), 0.0026),
                ((1.05 * toe_len * ca, 1.05 * toe_len * sa, -0.0075), 0.0012),
            ]
            for j in range(len(pts) - 1):
                _strut_between(pts[j][0], pts[j + 1][0], 0.5 * (pts[j][1] + pts[j + 1][1]), 10, v_tf, f_tf)
        p_tf = LEGS_MESH_DIR / f"toe_front_{side}.obj"
        _write_obj(p_tf, v_tf, f_tf)
        out[p_tf.name] = p_tf

        # Articulated Rear Hallux Opposition Talon (-X)
        p_tr = LEGS_MESH_DIR / f"toe_rear_{side}.obj"
        _build_claw_toe_mesh(p_tr, [
            ((0.0, 0.0, 0.0), 0.0038),
            ((-0.016, 0.0, -0.0015), 0.0034),
            ((-0.028, 0.0, -0.0035), 0.0026),
            ((-0.036, 0.0, -0.0080), 0.0012),
        ])
        out[p_tr.name] = p_tr

    return out


def write_stage2_leg_bench_mjcf(mjcf_out: Path | None = None) -> Path:
    """
    Generate modular MJCF `stage2_legs_bench.xml` with free 6-DOF bipedal walking terrain + optional
    wooden/carbon landing perch bar, full 0.950 kg payload mass, visible actuators, thigh pushrods,
    and elastic ankle jump springs.
    """
    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "stage2_legs_bench.xml")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    mesh_assets = [
        '    <mesh name="m_chassis" file="raven_legs/raven_chassis_frame.obj"/>',
        '    <mesh name="m_battery" file="raven_legs/payload_lipo_3s.obj"/>',
        '    <mesh name="m_leg_servo" file="raven_legs/leg_servo_drum.obj"/>',
        '    <mesh name="m_leg_horn" file="raven_legs/leg_servo_horn.obj"/>',
    ]
    legs_xml: list[str] = []
    tendon_xml: list[str] = []
    eq_xml: list[str] = []
    act_xml: list[str] = []

    for side, s in [("l", +1.0), ("r", -1.0)]:
        su = side.upper()
        mesh_assets.extend([
            f'    <mesh name="m_hip_yoke_{side}" file="raven_legs/hip_yoke_{su}.obj"/>',
            f'    <mesh name="m_femur_{side}" file="raven_legs/femur_{su}.obj"/>',
            f'    <mesh name="m_tibia_{side}" file="raven_legs/tibia_{su}.obj"/>',
            f'    <mesh name="m_tarsus_{side}" file="raven_legs/tarsus_{su}.obj"/>',
            f'    <mesh name="m_foot_hub_{side}" file="raven_legs/foot_hub_{su}.obj"/>',
            f'    <mesh name="m_toe_front_{side}" file="raven_legs/toe_front_{su}.obj"/>',
            f'    <mesh name="m_toe_rear_{side}" file="raven_legs/toe_rear_{su}.obj"/>',
        ])

        legs_xml.append(f"""      <!-- ==================== {su} MOTORIZED RAVEN LEG ASSEMBLY ==================== -->
      <!-- Pelvis-mounted Hip Abduction & Knee Actuator Housing -->
      <geom name="abd_servo_{side}" class="mech_visual" mesh="m_leg_servo" pos="-0.005 {s * 0.042:.4f} -0.002" euler="0 0 1.5708" material="mat_alu"/>

      <body name="hip_yoke_{side}" pos="-0.005 {s * 0.058:.4f} -0.015">
        <joint name="hip_abd_{side}_joint" type="hinge" axis="1 0 0" range="-0.42 0.42" limited="true" armature="0.005" damping="0.18"/>
        <inertial pos="0 0 0" mass="0.025" diaginertia="1.5e-5 1.5e-5 1.5e-5"/>
        <geom name="yoke_geom_{side}" class="mech_visual" mesh="m_hip_yoke_{side}" material="mat_carbon"/>
        <geom name="hip_servo_geom_{side}" class="mech_visual" mesh="m_leg_servo" pos="0 {s * 0.014:.4f} 0" material="mat_alu"/>
        <geom name="knee_servo_geom_{side}" class="mech_visual" mesh="m_leg_servo" pos="-0.024 {s * 0.014:.4f} +0.016" material="mat_ti"/>

        <!-- Pelvis-mounted Rotating Brass Knee Drive Horn + Titanium Pushrod Link -->
        <body name="knee_horn_{side}" pos="-0.024 {s * 0.024:.4f} +0.016">
          <joint name="knee_horn_{side}_joint" type="hinge" axis="0 1 0" armature="0.0005" damping="0.005"/>
          <inertial pos="0.012 0 0" mass="0.004" diaginertia="2e-6 2e-6 2e-6"/>
          <geom name="knee_horn_geom_{side}" class="mech_visual" mesh="m_leg_horn" material="mat_brass"/>
          <site name="site_knee_horn_{side}" pos="+0.024 0 0" size="0.0024" material="mat_brass"/>
        </body>

        <!-- SEGMENT 1: 3-DOF Hip Ball Joint (Abduction -> Hip Yaw Rotation -> Hip Pitch Femur) -->
        <body name="femur_{side}" pos="0 0 0">
          <joint name="hip_yaw_{side}_joint" type="hinge" axis="0 0 1" range="-0.42 0.42" limited="true" armature="0.004" damping="0.14"/>
          <joint name="hip_pitch_{side}_joint" type="hinge" axis="0 -1 0" range="-0.55 1.85" limited="true" armature="0.008" damping="0.22"/>
          <inertial pos="0 0 {-0.5 * L1_FEMUR:.4f}" mass="0.028" diaginertia="3e-5 3e-5 1e-5"/>
          <geom name="femur_geom_{side}" class="mech_visual" mesh="m_femur_{side}" material="mat_ti"/>

          <!-- SEGMENT 2: Tibiotarsus (L2 = 92 mm; +q bends backward behind femur!) -->
          <body name="tibia_{side}" pos="0 0 {-L1_FEMUR:.4f}">
            <joint name="knee_pitch_{side}_joint" type="hinge" axis="0 1 0" range="0.12 2.40" limited="true" armature="0.008" damping="0.22"/>
            <inertial pos="0 0 {-0.5 * L2_TIBIA:.4f}" mass="0.024" diaginertia="3e-5 3e-5 1e-5"/>
            <geom name="tibia_geom_{side}" class="mech_visual" mesh="m_tibia_{side}" material="mat_alu"/>
            <site name="site_tibia_clevis_{side}" pos="+0.014 {s * 0.014:.4f} +0.022" size="0.0022" material="mat_ti"/>
            <site name="site_tibia_spring_{side}" pos="-0.018 0 -0.044" size="0.0022" material="mat_brass"/>

            <!-- SEGMENT 3: Tarsometatarsus (L3 = 68 mm; +q drives ankle forward/catapult jump) -->
            <body name="tarsus_{side}" pos="0 0 {-L2_TIBIA:.4f}">
              <joint name="ankle_pitch_{side}_joint" type="hinge" axis="0 -1 0" range="-0.35 1.90" limited="true" armature="0.006" damping="0.16"/>
              <inertial pos="0 0 {-0.5 * L3_TARSUS:.4f}" mass="0.016" diaginertia="1.5e-5 1.5e-5 5e-6"/>
              <geom name="tarsus_geom_{side}" class="mech_visual" mesh="m_tarsus_{side}" material="mat_carbon"/>
              <site name="site_tarsus_spring_{side}" pos="-0.019 0 -0.014" size="0.0022" material="mat_brass"/>
              <site name="site_tarsus_tendon_{side}" pos="-0.007 0 -0.056" size="0.0018" material="mat_dyneema"/>

              <!-- SEGMENT 4: Broad 4-Toe Eagle Talon Foot (subtalar roll compliance + active level pitch!) -->
              <body name="foot_{side}" pos="0 0 {-L3_TARSUS:.4f}">
                <joint name="foot_roll_{side}_joint" type="hinge" axis="1 0 0" range="-0.35 0.35" limited="true" stiffness="1.2" damping="0.14" armature="0.002"/>
                <joint name="foot_pitch_{side}_joint" type="hinge" axis="0 -1 0" range="-1.10 1.10" limited="true" armature="0.004" damping="0.12"/>
                <inertial pos="+0.008 0 -0.004" mass="0.014" diaginertia="1.2e-5 1.8e-5 1.8e-5"/>
                <geom name="foot_hub_geom_{side}" class="mech_visual" mesh="m_foot_hub_{side}" material="mat_ti"/>
                <!-- Main heel & lateral tripod stability rubberized pads (contype/conaffinity=1) -->
                <geom name="foot_heel_pad_{side}" type="capsule" fromto="-0.006 0 -0.0045 +0.016 0 -0.0045" size="0.0045" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>

                <body name="toe_front_{side}" pos="+0.018 0 -0.003">
                  <joint name="toe_front_{side}_joint" type="hinge" axis="0 -1 0" range="-0.25 1.15" limited="true" armature="0.0008" damping="0.02"/>
                  <inertial pos="0.020 0 0" mass="0.004" diaginertia="3e-6 3e-6 4e-6"/>
                  <geom name="toe_front_geom_{side}" class="mech_visual" mesh="m_toe_front_{side}" material="mat_claw_horn"/>
                  <geom name="toe_pad_mid_{side}" type="capsule" fromto="0 0 -0.0012 +0.044 0 -0.0018" size="0.0042" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <geom name="toe_pad_in_{side}" type="capsule" fromto="0 {s*0.008:.4f} -0.0012 +0.038 {s*0.026:.4f} -0.0018" size="0.0040" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <geom name="toe_pad_out_{side}" type="capsule" fromto="0 {-s*0.008:.4f} -0.0012 +0.038 {-s*0.026:.4f} -0.0018" size="0.0040" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <site name="site_toe_fwd_cable_{side}" pos="+0.012 0 +0.002" size="0.0015" material="mat_brass"/>
                </body>

                <body name="toe_rear_{side}" pos="-0.016 0 -0.003">
                  <joint name="toe_rear_{side}_joint" type="hinge" axis="0 1 0" range="-0.25 1.15" limited="true" armature="0.0008" damping="0.02"/>
                  <inertial pos="-0.015 0 0" mass="0.003" diaginertia="2e-6 2e-6 2e-6"/>
                  <geom name="toe_rear_geom_{side}" class="mech_visual" mesh="m_toe_rear_{side}" material="mat_claw_horn"/>
                  <geom name="toe_pad_rear_{side}" type="capsule" fromto="0 0 -0.0012 -0.028 0 -0.0018" size="0.0042" friction="1.8 0.02 0.01" solref="0.006 1" solimp="0.92 0.98 0.001" material="mat_claw_horn" contype="1" conaffinity="1"/>
                  <site name="site_toe_aft_cable_{side}" pos="-0.006 0 +0.002" size="0.0015" material="mat_brass"/>
                </body>
              </body>
            </body>
          </body>
        </body>
      </body>""")

        # Real visible Titanium pushrod (pelvis knee horn -> tibia lever) + golden Elastic Ankle Spring + Dyneema talon cable
        tendon_xml.extend([
            f"""    <spatial name="rod_knee_{side}" width="0.0026" material="mat_ti">
      <site site="site_knee_horn_{side}"/>
      <site site="site_tibia_clevis_{side}"/>
    </spatial>""",
            f"""    <spatial name="spring_ankle_{side}" width="0.0028" material="mat_lipo" stiffness="14.0" damping="0.8">
      <site site="site_tibia_spring_{side}"/>
      <site site="site_tarsus_spring_{side}"/>
    </spatial>""",
            f"""    <spatial name="talon_cable_{side}" width="0.0014" material="mat_dyneema">
      <site site="site_tarsus_tendon_{side}"/>
      <site site="site_toe_aft_cable_{side}"/>
      <site site="site_toe_fwd_cable_{side}"/>
    </spatial>""",
        ])

        eq_xml.append(
            f'    <joint name="eq_knee_horn_{side}" joint1="knee_horn_{side}_joint" '
            f'joint2="knee_pitch_{side}_joint" polycoef="0 0.72 0 0 0" solref="0.004 1"/>'
        )
        eq_xml.append(
            f'    <joint name="eq_toe_rear_{side}" joint1="toe_rear_{side}_joint" '
            f'joint2="toe_front_{side}_joint" polycoef="0 1.00 0 0 0" solref="0.004 1"/>'
        )

    # Control sliders (0-3 read by Python) + high-authority Position Servos driving every leg joint!
    act_xml.extend([
        '    <general name="Walk_Speed (0..1)" joint="hip_pitch_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>',
        '    <general name="Turn_Steer (-1..+1)" joint="hip_pitch_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="-1 1"/>',
        '    <general name="Jump_Trigger (0/1)" joint="hip_pitch_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>',
        '    <general name="SlowMo (0.05..1)" joint="hip_pitch_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0.05 1.0"/>',
        '    <position name="Hip_Abd_L" joint="hip_abd_l_joint" kp="56.0" kv="3.6" ctrllimited="true" ctrlrange="-0.40 0.40"/>',
        '    <position name="Hip_Abd_R" joint="hip_abd_r_joint" kp="56.0" kv="3.6" ctrllimited="true" ctrlrange="-0.40 0.40"/>',
        '    <position name="Hip_Pitch_L" joint="hip_pitch_l_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="-0.55 1.85"/>',
        '    <position name="Hip_Pitch_R" joint="hip_pitch_r_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="-0.55 1.85"/>',
        '    <position name="Knee_Pitch_L" joint="knee_pitch_l_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="0.12 2.40"/>',
        '    <position name="Knee_Pitch_R" joint="knee_pitch_r_joint" kp="72.0" kv="3.8" ctrllimited="true" ctrlrange="0.12 2.40"/>',
        '    <position name="Ankle_Pitch_L" joint="ankle_pitch_l_joint" kp="60.0" kv="3.0" ctrllimited="true" ctrlrange="-0.35 1.90"/>',
        '    <position name="Ankle_Pitch_R" joint="ankle_pitch_r_joint" kp="60.0" kv="3.0" ctrllimited="true" ctrlrange="-0.35 1.90"/>',
        '    <position name="Foot_Pitch_L" joint="foot_pitch_l_joint" kp="28.0" kv="2.0" ctrllimited="true" ctrlrange="-1.10 1.10"/>',
        '    <position name="Foot_Pitch_R" joint="foot_pitch_r_joint" kp="28.0" kv="2.0" ctrllimited="true" ctrlrange="-1.10 1.10"/>',
        '    <position name="Talon_Grip_L" joint="toe_front_l_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.20 1.10"/>',
        '    <position name="Talon_Grip_R" joint="toe_front_r_joint" kp="6.0" kv="0.4" ctrllimited="true" ctrlrange="-0.20 1.10"/>',
        '    <position name="Hip_Yaw_L" joint="hip_yaw_l_joint" kp="36.0" kv="2.2" ctrllimited="true" ctrlrange="-0.40 0.40"/>',
        '    <position name="Hip_Yaw_R" joint="hip_yaw_r_joint" kp="36.0" kv="2.2" ctrllimited="true" ctrlrange="-0.40 0.40"/>',
    ])

    xml = f"""<mujoco model="stage2_raven_legs_bench">
  <compiler meshdir="../meshes"/>
  <include file="aquila_defaults.xml"/>

  <visual>
    <global offwidth="1280" offheight="800"/>
    <quality shadowsize="4096"/>
    <map znear="0.005" zfar="80" shadowclip="2.5"/>
  </visual>

  <asset>
    <material name="mat_lipo" rgba="0.90 0.72 0.10 1" specular="0.25" shininess="0.35"/>
    <material name="mat_dyneema" rgba="0.95 0.90 0.72 1" specular="0.10" shininess="0.20"/>
    <material name="mat_claw_horn" rgba="0.18 0.15 0.12 1" specular="0.35" shininess="0.45"/>
    <material name="mat_wood_perch" rgba="0.42 0.28 0.16 1" specular="0.12" shininess="0.20"/>
{chr(10).join(mesh_assets)}
  </asset>

  <worldbody>
    <light pos="1.0 -1.2 1.8" dir="-0.40 0.45 -0.80" diffuse="0.96 0.96 0.96" castshadow="true"/>
    <light pos="-0.8 0.9 1.4" dir="0.35 -0.45 -0.75" diffuse="0.40 0.40 0.44" castshadow="false"/>
    <geom name="floor" type="plane" size="8 8 0.1" pos="0 0 0" material="mat_floor" friction="1.8 0.02 0.01"/>

    <!-- Optional Perch Dowel Rail ahead at X = +1.35 m & marker ticks every 0.25 m on the floor -->
    <geom name="perch_post_l" type="cylinder" size="0.012 0.045" pos="1.35 +0.28 0.045" material="mat_alu" contype="1" conaffinity="1"/>
    <geom name="perch_post_r" type="cylinder" size="0.012 0.045" pos="1.35 -0.28 0.045" material="mat_alu" contype="1" conaffinity="1"/>
    <geom name="perch_bar" type="capsule" fromto="1.35 -0.28 0.085 1.35 +0.28 0.085" size="0.014" material="mat_wood_perch" friction="1.8 0.02 0.01" contype="1" conaffinity="1"/>

    <!-- Free 6-DOF Full 0.950 kg Eagle Payload Chassis + Motorized Bipedal RAVEN Legs -->
    <body name="bird_chassis" pos="-0.35 0 0.229">
      <joint name="root_freejoint" type="free" damping="0.02"/>
      <!-- Full 0.950 kg system mass represented cleanly across payload chassis (0.580) + 145 g LiPo (0.145) + leg actuators (0.225) -->
      <inertial pos="+0.005 0 +0.006" mass="0.580" diaginertia="0.0160 0.0220 0.0300"/>
      <geom name="chassis_geom" class="mech_visual" mesh="m_chassis" material="mat_carbon"/>

      <body name="payload_battery" pos="-0.008 0 +0.006">
        <inertial pos="0 0 0" mass="0.145" diaginertia="0.00012 0.00015 0.00015"/>
        <geom name="battery_geom" class="mech_visual" mesh="m_battery" material="mat_lipo"/>
      </body>

{chr(10).join(legs_xml)}
    </body>
  </worldbody>

  <tendon>
{chr(10).join(tendon_xml)}
  </tendon>

  <equality>
{chr(10).join(eq_xml)}
  </equality>

  <actuator>
{chr(10).join(act_xml)}
  </actuator>
</mujoco>
"""
    out_path.write_text(xml, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    meshes = build_all_stage2_leg_meshes()
    print(f"Generated Stage 2 RAVEN leg meshes: {len(meshes)} files in {LEGS_MESH_DIR}")
    mjcf = write_stage2_leg_bench_mjcf()
    print(f"Generated Stage 2 RAVEN leg MJCF: {mjcf}")
