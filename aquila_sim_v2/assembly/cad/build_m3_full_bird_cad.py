"""
Milestone 3 Full Autonomous Bird CAD & Terrain Exporter (< 0.5 s runtime).
Reuses Milestone 1 drivetrain & Milestone 2 airframe/wings, and adds:
  - Sculpted 2-DOF horizon-stabilized raptor head + beak
  - Body-attached 3-DOF PigeonBot raptor fan tail (pitch, yaw, symmetric spread L/R blades)
  - EPFL RAVEN-inspired 4-DOF legs (hip, knee, ankle, 4-toe talons) + anatomical flexing leg tendons
  - Matching 129x129 runway & alpine foothills terrain PNG + visual perch rail
Generates `aquila_sim_v2/assembly/mjcf/aquila_m3_full.xml`.
"""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

from aquila_sim_v2.core.environment import EnvironmentModel
from .build_m1_drivetrain_cad import (
    ASSEMBLY_DIR,
    _bar_between_yz,
    _box,
    _cylinder_yz,
    _write_obj,
)
from .build_m2_airframe_cad import _add_quill_feather, build_all_airframe_meshes

M3_MESH_DIR = ASSEMBLY_DIR / "meshes" / "full_bird"


def _save_grayscale_png(path: Path, data_u8, w: int, h: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = b"".join(b"\x00" + data_u8[y].tobytes() for y in range(h))

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def build_all_full_bird_meshes() -> dict[str, Path]:
    build_all_airframe_meshes()
    M3_MESH_DIR.mkdir(parents=True, exist_ok=True)
    out: dict[str, Path] = {}

    # 1. High-Res Alpine Cliff Plateau -> Valley Heightmap PNG (257x257 over +-450 m, z_max=45 m)
    # Note: in MuJoCo PNG hfield, row 0 in image (top) corresponds to +Y max, row h-1 (bottom) to -Y min.
    import numpy as np

    n_grid = 257
    half_ext = 450.0
    z_max = 45.0
    xs = np.linspace(-half_ext, half_ext, n_grid)
    ys = np.linspace(half_ext, -half_ext, n_grid)  # Top-to-bottom image rows = +Y to -Y
    hm = np.zeros((n_grid, n_grid), dtype=np.uint8)
    for iy, y in enumerate(ys):
        for ix, x in enumerate(xs):
            h_m = EnvironmentModel.cliff_valley_height_m(float(x), float(y))
            hm[iy, ix] = int(round(max(0.0, min(1.0, h_m / z_max)) * 255.0))
    # Smooth far mountain peak along edge (+X>380, |Y|>360) hits exact 45.0 m (255) without a 1-px needle
    xx, yy = np.meshgrid(xs, ys)
    far_peak = 45.0 * np.exp(-(((xx - 410.0) / 70.0) ** 2 + ((yy - 410.0) / 70.0) ** 2))
    hm = np.maximum(hm, np.clip(np.round(far_peak / z_max * 255.0), 0, 255).astype(np.uint8))
    hm[0, -1] = 255
    hm[n_grid // 2, n_grid - 1] = 0
    p_hf = M3_MESH_DIR / "alpine_heightmap.png"
    _save_grayscale_png(p_hf, hm, n_grid, n_grid)
    out[p_hf.name] = p_hf

    # 2. Sleek Lofted Raptor Skull & Hooked Eagle Beak (origin at neck gimbal pivot X=0, extends fwd +X)
    v_hd, f_hd = [], []
    # Smooth elliptical loft stations: (x, z_center, ry_half, rz_half)
    stations = [
        (-0.022, +0.000, 0.024, 0.022),
        (-0.005, +0.001, 0.025, 0.023),
        (+0.018, +0.003, 0.023, 0.022),
        (+0.040, +0.004, 0.019, 0.018),
        (+0.056, +0.002, 0.014, 0.013),
        (+0.070, -0.001, 0.009, 0.009),
        (+0.084, -0.004, 0.006, 0.006),
        (+0.095, -0.009, 0.004, 0.0045),
        (+0.103, -0.016, 0.0018, 0.0022),
    ]
    n_seg = 18
    rings = []
    for sx, sz, ry, rz in stations:
        ring = []
        for j in range(n_seg):
            ang = 2.0 * math.pi * j / n_seg
            v_hd.append((sx, ry * math.cos(ang), sz + rz * math.sin(ang)))
            ring.append(len(v_hd) - 1)
        rings.append(ring)
    for r_i in range(len(rings) - 1):
        r0, r1 = rings[r_i], rings[r_i + 1]
        for j in range(n_seg):
            jn = (j + 1) % n_seg
            f_hd.append((r0[j], r1[jn], r1[j]))
            f_hd.append((r0[j], r0[jn], r1[jn]))
    # Cap back collar & beak tip cleanly (0-based indices for _write_obj)
    v_hd.append((stations[0][0], 0.0, stations[0][1]))
    c_back = len(v_hd) - 1
    for j in range(n_seg):
        f_hd.append((c_back, rings[0][(j + 1) % n_seg], rings[0][j]))
    v_hd.append((stations[-1][0] + 0.002, 0.0, stations[-1][1] - 0.002))
    c_tip = len(v_hd) - 1
    for j in range(n_seg):
        f_hd.append((c_tip, rings[-1][j], rings[-1][(j + 1) % n_seg]))
    p_hd = M3_MESH_DIR / "head_raptor.obj"
    _write_obj(p_hd, v_hd, f_hd)
    out[p_hd.name] = p_hd

    # 3. 3-DOF PigeonBot Tail Fan Components (center hub + symmetrical L/R spreading feather banks)
    v_tc, f_tc = [], []
    _box(-0.055, +0.005, -0.020, +0.020, -0.006, +0.006, v_tc, f_tc)
    for idx in (-1, 0, 1):
        _add_quill_feather(
            v_tc, f_tc,
            y0=idx * 0.012, x0=-0.020, z0=0.0,
            dy=idx * 0.028, dx=-0.210, dz=0.002,
            chord=0.036,
        )
    p_tc = M3_MESH_DIR / "tail_center_fan.obj"
    _write_obj(p_tc, v_tc, f_tc)
    out[p_tc.name] = p_tc

    for side, s in [("L", +1.0), ("R", -1.0)]:
        v_tf, f_tf = [], []
        _box(-0.032, 0.0, min(0.0, s * 0.024), max(0.0, s * 0.024), -0.002, +0.002, v_tf, f_tf)
        for k in range(4):
            frac = (k + 1) / 4.0
            ang = math.radians(8.0 + 18.0 * frac)
            q_len = 0.215 - 0.014 * frac
            _add_quill_feather(
                v_tf, f_tf,
                y0=s * 0.010 * frac, x0=-0.012, z0=0.0,
                dy=s * q_len * math.sin(ang), dx=-q_len * math.cos(ang), dz=0.002,
                chord=0.034 - 0.003 * frac,
            )
        p_tf = M3_MESH_DIR / f"tail_wing_{side}.obj"
        _write_obj(p_tf, v_tf, f_tf)
        out[p_tf.name] = p_tf

    # 4. EPFL RAVEN Articulated Legs (femur 62 mm down along -Z, tarsus 78 mm down along -Z, 4-toe claw foot)
    v_fem, f_fem = [], []
    _cylinder_yz(-0.006, +0.006, 0.0065, 0.0, 0.0, 18, v_fem, f_fem)
    _bar_between_yz(0.0, 0.007, 0.0, 0.0, 0.0, -0.062, 0.0085, v_fem, f_fem)
    p_fem = M3_MESH_DIR / "leg_femur_62mm.obj"
    _write_obj(p_fem, v_fem, f_fem)
    out[p_fem.name] = p_fem

    v_tar, f_tar = [], []
    _bar_between_yz(0.0, 0.006, 0.0, 0.0, 0.0, -0.078, 0.0065, v_tar, f_tar)
    p_tar = M3_MESH_DIR / "leg_tarsus_78mm.obj"
    _write_obj(p_tar, v_tar, f_tar)
    out[p_tar.name] = p_tar

    v_ft, f_ft = [], []
    # Foot hub + 3 front toes (+X) & curved talons
    _box(-0.008, +0.010, -0.008, +0.008, -0.004, +0.004, v_ft, f_ft)
    for dy_t in (-0.012, 0.0, +0.012):
        _box(+0.004, +0.038, dy_t - 0.0025, dy_t + 0.0025, -0.004, +0.002, v_ft, f_ft)
        _box(+0.036, +0.044, dy_t - 0.0015, dy_t + 0.0015, -0.008, +0.001, v_ft, f_ft)
    p_ft = M3_MESH_DIR / "foot_front_toes.obj"
    _write_obj(p_ft, v_ft, f_ft)
    out[p_ft.name] = p_ft

    v_hx, f_hx = [], []
    # Rear locking hallux toe (-X)
    _box(-0.030, -0.004, -0.003, +0.003, -0.004, +0.002, v_hx, f_hx)
    _box(-0.036, -0.028, -0.002, +0.002, -0.008, +0.001, v_hx, f_hx)
    p_hx = M3_MESH_DIR / "foot_hallux_toe.obj"
    _write_obj(p_hx, v_hx, f_hx)
    out[p_hx.name] = p_hx

    return out


def write_full_bird_mjcf(mjcf_out: Path | None = None) -> Path:
    """
    Generate `aquila_m3_full.xml`: complete 0.950 kg free-moving Aquila Orni-2 on alpine runway
    with 24:1 dual drivetrains, closed-loop 4-bar linkages, morphing 1.50 m wings, sliding 3S LiPo,
    3-DOF fan tail, stabilized head, and articulated RAVEN walking/jumping/perching legs.
    """
    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "aquila_m3_full.xml")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    bays = []
    legs = []
    leg_tendons = []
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
        ax_twist = "0 -1 0"
        ax_fold = "0 0 -1" if side == "l" else "0 0 1"
        ax_alula = "0 1 0" if side == "l" else "0 -1 0"
        dx_s2_crk = x_s2 - x_crk
        dx_s1_s2 = x_s1 - x_s2
        x_fw = x_s1 + 0.0055
        y_fw_mid = s * 0.0300
        y_fw_half = 0.0220
        x_sh_col = +0.0040 if side == "l" else -0.0200
        x_wing_off = -0.0120 if side == "l" else +0.0120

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

      <body name="rocker_{side}" pos="{x_crk:.6f} {ys:.6f} {zs:.6f}">
        <joint name="rocker_{side}_joint" type="hinge" axis="{ax_flap}"/>
        <inertial pos="0 {s * 0.020:.3f} -0.005" mass="0.015" diaginertia="0.00002 0.00001 0.00002"/>
        <geom name="rocker_cuff_{side}" class="mech_visual" mesh="m_rocker_{side}" material="mat_alu"/>

        <body name="wing_inner_{side}" pos="0 {s * 0.025:.4f} 0" euler="{s * 0.4799655:.6f} 0 0">
          <joint name="twist_{side}_joint" type="hinge" axis="{ax_twist}" range="-0.24 0.24" limited="true" damping="0.08"/>
          <inertial pos="{x_wing_off - 0.04:.3f} {s * 0.140:.3f} 0" mass="0.048" diaginertia="0.0012 0.0002 0.0013"/>
          <geom name="wing_in_geom_{side}" class="mech_visual" mesh="m_wing_in_{side}" material="mat_wing_brown"/>
          <geom name="wing_in_col_{side}" class="collision_prim" type="capsule" fromto="{x_wing_off - 0.03:.4f} {s * 0.04:.4f} 0 {x_wing_off - 0.03:.4f} {s * 0.26:.4f} 0" size="0.011" rgba="0 0 0 0" friction="0.4 0.01 0.001" contype="2" conaffinity="1"/>

          <body name="alula_{side}" pos="{x_wing_off + 0.025:.4f} {s * 0.210:.4f} 0.006">
            <joint name="alula_{side}_joint" type="hinge" axis="{ax_alula}" range="0 0.44" limited="true" damping="0.02"/>
            <inertial pos="0 {s * 0.030:.3f} 0" mass="0.004" diaginertia="0.00001 0.00001 0.00001"/>
            <geom name="alula_geom_{side}" class="mech_visual" mesh="m_alula_{side}" material="mat_wing_tan"/>
          </body>

          <body name="wing_outer_{side}" pos="{x_wing_off:.4f} {s * 0.280:.4f} 0">
            <joint name="wrist_fold_{side}_joint" type="hinge" axis="{ax_fold}" range="0 0.50" limited="true" damping="0.12"/>
            <inertial pos="-0.04 {s * 0.175:.3f} 0" mass="0.032" diaginertia="0.0016 0.00015 0.0017"/>
            <geom name="wrist_cap_{side}" type="cylinder" size="0.006 0.007" pos="0 0 0" material="mat_ti" contype="0" conaffinity="0" group="1"/>
            <geom name="wing_out_geom_{side}" class="mech_visual" mesh="m_wing_out_{side}" material="mat_wing_tip"/>
            <geom name="wing_out_col_{side}" class="collision_prim" type="capsule" fromto="-0.02 {s * 0.03:.3f} 0 -0.04 {s * 0.37:.3f} 0" size="0.010" rgba="0 0 0 0" friction="0.4 0.01 0.001" contype="2" conaffinity="1"/>
          </body>
        </body>
      </body>""")

        # EPFL RAVEN Articulated Multifunctional Leg (Mounted wide on chassis skid rails at X=-0.044, Y=+/-0.056, Z=-0.072)
        legs.append(f"""      <!-- ==================== {side.upper()} RAVEN LEG + DARK TALON CLAWS ==================== -->
      <site name="hip_ten_origin_{side}" pos="-0.056 {s * 0.052:.4f} -0.058" size="0.0015"/>
      <body name="leg_femur_{side}" pos="-0.044 {s * 0.056:.4f} -0.072">
        <joint name="hip_{side}_joint" type="hinge" axis="0 -1 0" range="-1.25 1.15" limited="true" damping="0.05"/>
        <inertial pos="0 0 -0.030" mass="0.009" diaginertia="0.00001 0.00001 0.000003"/>
        <geom name="femur_geom_{side}" class="mech_visual" mesh="m_femur" material="mat_carbon"/>
        <site name="knee_ext_site_{side}" pos="-0.008 0 -0.055" size="0.0015"/>

        <body name="leg_tarsus_{side}" pos="0 0 -0.062">
          <joint name="knee_{side}_joint" type="hinge" axis="0 1 0" range="-0.35 1.75" limited="true" damping="0.04"/>
          <inertial pos="0 0 -0.039" mass="0.006" diaginertia="0.000008 0.000008 0.000002"/>
          <geom name="tarsus_geom_{side}" class="mech_visual" mesh="m_tarsus" material="mat_ti"/>
          <site name="ankle_ten_site_{side}" pos="-0.005 0 -0.074" size="0.0015"/>

          <body name="foot_{side}" pos="0 0 -0.078">
            <joint name="ankle_{side}_joint" type="hinge" axis="0 1 0" range="-1.20 1.10" limited="true" damping="0.03"/>
            <inertial pos="0.008 0 -0.003" mass="0.004" diaginertia="0.000003 0.000004 0.000004"/>
            <geom name="foot_fwd_{side}" class="mech_visual" mesh="m_foot_fwd" material="mat_talon"/>
            <!-- Soft compliant high-traction talon pads (prevent bounce & give solid single-leg stance) -->
            <geom name="pad_heel_{side}" type="sphere" size="0.006" pos="-0.008 0 -0.003" rgba="0 0 0 0" condim="4" friction="1.6 0.03 0.01" solref="0.016 1.2" solimp="0.90 0.95 0.002" contype="2" conaffinity="1" group="0"/>
            <geom name="pad_toe_l_{side}" type="sphere" size="0.006" pos="+0.034 +0.013 -0.003" rgba="0 0 0 0" condim="4" friction="1.6 0.03 0.01" solref="0.016 1.2" solimp="0.90 0.95 0.002" contype="2" conaffinity="1" group="0"/>
            <geom name="pad_toe_r_{side}" type="sphere" size="0.006" pos="+0.034 -0.013 -0.003" rgba="0 0 0 0" condim="4" friction="1.6 0.03 0.01" solref="0.016 1.2" solimp="0.90 0.95 0.002" contype="2" conaffinity="1" group="0"/>

            <body name="hallux_{side}" pos="-0.004 0 -0.002">
              <joint name="talon_grip_{side}_joint" type="hinge" axis="0 1 0" range="-0.15 0.95" limited="true" damping="0.01"/>
              <inertial pos="-0.015 0 -0.002" mass="0.001" diaginertia="0.000001 0.000001 0.000001"/>
              <geom name="hallux_geom_{side}" class="mech_visual" mesh="m_foot_hx" material="mat_steel"/>
              <geom name="pad_hx_{side}" type="sphere" size="0.005" pos="-0.028 0 -0.003" rgba="0 0 0 0" condim="4" friction="1.6 0.03 0.01" solref="0.016 1.2" contype="2" conaffinity="1" group="0"/>
            </body>
          </body>
        </body>
      </body>""")

        leg_tendons.append(f"""    <spatial name="dyneema_leg_tendon_{side}" width="0.0010" material="mat_pom">
      <site site="hip_ten_origin_{side}"/>
      <site site="knee_ext_site_{side}"/>
      <site site="ankle_ten_site_{side}"/>
    </spatial>""")

    xml = f"""<mujoco model="aquila_m3_full_bird">
  <compiler angle="radian" inertiafromgeom="false" meshdir="../meshes"/>
  <option timestep="0.0005" gravity="0 0 -9.80665" integrator="implicitfast" iterations="60" tolerance="1e-10"/>
  <statistic extent="3.0" center="0 0 0.25"/>
  <visual>
    <quality shadowsize="4096"/>
    <map znear="0.008" zfar="500" shadowclip="2.5"/>
    <global offwidth="1280" offheight="720"/>
    <headlight ambient="0.38 0.40 0.44" diffuse="0.72 0.72 0.70" specular="0.28 0.28 0.28"/>
  </visual>

  <default>
    <joint damping="0.0" armature="0.0"/>
    <geom condim="3" friction="0.8 0.01 0.001"/>
    <equality solref="0.002 1" solimp="0.99 0.999 0.0005"/>
    <default class="mech_visual">
      <geom type="mesh" contype="0" conaffinity="0" group="1"/>
    </default>
    <default class="collision_prim">
      <geom contype="1" conaffinity="1" group="0"/>
    </default>
  </default>

  <asset>
    <texture name="alpine_sky" type="skybox" builtin="gradient" rgb1="0.44 0.68 0.94" rgb2="0.84 0.92 0.99" width="256" height="256"/>
    <material name="mat_carbon" rgba="0.12 0.13 0.15 1" specular="0.35" shininess="0.4"/>
    <material name="mat_alu" rgba="0.54 0.57 0.62 1" specular="0.45" shininess="0.6"/>
    <material name="mat_brass" rgba="0.86 0.66 0.18 1" specular="0.7" shininess="0.8"/>
    <material name="mat_talon" rgba="0.26 0.23 0.20 1" specular="0.45" shininess="0.55"/>
    <material name="mat_cliff" rgba="0.42 0.39 0.35 1" specular="0.08" shininess="0.1"/>
    <material name="mat_cliff_edge" rgba="0.62 0.54 0.38 1" specular="0.08" shininess="0.1"/>
    <material name="mat_pom" rgba="0.82 0.80 0.74 1" specular="0.25" shininess="0.3"/>
    <material name="mat_steel" rgba="0.52 0.56 0.62 1" specular="0.8" shininess="0.85"/>
    <material name="mat_ti" rgba="0.46 0.47 0.50 1" specular="0.6" shininess="0.65"/>
    <material name="mat_copper" rgba="0.78 0.34 0.10 1" specular="0.75" shininess="0.75"/>
    <material name="mat_bell" rgba="0.15 0.16 0.20 1" specular="0.65" shininess="0.7"/>
    <texture name="terrain_tex" type="2d" builtin="checker" rgb1="0.25 0.38 0.22" rgb2="0.22 0.34 0.19" width="256" height="256" mark="edge" markrgb="0.35 0.48 0.30"/>
    <material name="mat_terrain" texture="terrain_tex" texrepeat="60 60" reflectance="0.04"/>
    <material name="mat_runway" rgba="0.28 0.30 0.34 1" specular="0.1" shininess="0.1"/>
    <material name="mat_oak" rgba="0.38 0.26 0.14 1" specular="0.2" shininess="0.2"/>
    <material name="mat_wing_brown" rgba="0.34 0.22 0.12 1" specular="0.15" shininess="0.25"/>
    <material name="mat_wing_tan" rgba="0.50 0.35 0.20 1" specular="0.15" shininess="0.25"/>
    <material name="mat_wing_tip" rgba="0.22 0.15 0.09 1" specular="0.20" shininess="0.30"/>
    <material name="mat_head_gold" rgba="0.44 0.29 0.13 1" specular="0.22" shininess="0.32"/>
    <material name="mat_lipo" rgba="0.88 0.70 0.08 1" specular="0.25" shininess="0.40"/>
    <material name="mat_wire_red" rgba="0.82 0.12 0.10 1"/>
    <material name="mat_wire_blk" rgba="0.10 0.10 0.12 1"/>

    <hfield name="alpine_hf" file="full_bird/alpine_heightmap.png" size="450 450 45 0.5"/>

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

    <mesh name="m_head" file="full_bird/head_raptor.obj"/>
    <mesh name="m_tail_c" file="full_bird/tail_center_fan.obj"/>
    <mesh name="m_tail_l" file="full_bird/tail_wing_L.obj"/>
    <mesh name="m_tail_r" file="full_bird/tail_wing_R.obj"/>
    <mesh name="m_femur" file="full_bird/leg_femur_62mm.obj"/>
    <mesh name="m_tarsus" file="full_bird/leg_tarsus_78mm.obj"/>
    <mesh name="m_foot_fwd" file="full_bird/foot_front_toes.obj"/>
    <mesh name="m_foot_hx" file="full_bird/foot_hallux_toe.obj"/>
  </asset>

  <worldbody>
    <light pos="40 -60 120" dir="-0.35 0.45 -0.82" diffuse="0.98 0.96 0.92" castshadow="true"/>
    <!-- Alpine Cliff -> Valley Heightfield + Solid Flat Cliff Overlook Launch Plateau (top at Z = 36.000 m, cliff drop at X = +4.0 m) -->
    <geom name="terrain_geom" type="hfield" hfield="alpine_hf" material="mat_terrain" condim="4" friction="1.4 0.02 0.005" contype="1" conaffinity="2"/>
    <geom name="cliff_plateau" type="box" size="17.0 12.0 0.25" pos="-13.0 0 35.75" material="mat_cliff" condim="4" friction="1.5 0.02 0.005" contype="1" conaffinity="2"/>
    <geom name="cliff_edge_curb" type="box" size="0.18 11.8 0.01" pos="3.82 0 36.002" material="mat_cliff_edge" contype="0" conaffinity="0" group="1"/>
    <!-- Visual Valley Landing Strip down below (X = +45..+225 m, Z = 0.0 m) & Field Perch -->
    <geom name="runway_strip" type="box" size="90 4.0 0.015" pos="135 0 0.015" material="mat_runway" contype="0" conaffinity="0" group="1"/>
    <geom name="perch_post_l" type="cylinder" size="0.03 0.42" pos="85 +0.6 0.42" material="mat_oak" contype="1" conaffinity="2"/>
    <geom name="perch_post_r" type="cylinder" size="0.03 0.42" pos="85 -0.6 0.42" material="mat_oak" contype="1" conaffinity="2"/>
    <geom name="perch_rail" type="capsule" size="0.022 0.65" euler="1.5707963 0 0" pos="85 0 0.85" material="mat_oak" condim="4" friction="1.6 0.02 0.01" contype="1" conaffinity="2"/>

    <!-- Free-Flying & Walking Aquila Orni-2 spawned upright 1.4 m back from cliff edge on Alpine Plateau (Z = 36.205 m) -->
    <body name="airframe" pos="2.632 0 36.205">
      <freejoint name="root_freejoint"/>
      <!-- Remaining chassis mass = 0.950 kg EXACT across chassis, 145g LiPo, legs, tail, head, dual motors & wings -->
      <inertial pos="-0.032 0 -0.012" mass="0.347" diaginertia="0.0150 0.0220 0.0330"/>
      <geom name="chassis_geom" class="mech_visual" mesh="m_fuselage" material="mat_carbon"/>

      <!-- Safety Belly Skid & Nose Collision Capsules (prevent mesh pass-through on terrain) -->
      <geom name="skid_col_f" class="collision_prim" type="sphere" size="0.016" pos="+0.18 0 -0.045" rgba="0 0 0 0" friction="0.4 0.01 0.001" contype="2" conaffinity="1"/>
      <geom name="skid_col_bl" class="collision_prim" type="capsule" fromto="-0.22 +0.034 -0.092 +0.06 +0.034 -0.092" size="0.008" rgba="0 0 0 0" friction="0.5 0.01 0.001" contype="2" conaffinity="1"/>
      <geom name="skid_col_br" class="collision_prim" type="capsule" fromto="-0.22 -0.034 -0.092 +0.06 -0.034 -0.092" size="0.008" rgba="0 0 0 0" friction="0.5 0.01 0.001" contype="2" conaffinity="1"/>

      <!-- 2-DOF Horizon-Stabilized Eagle Head (mounted forward on +0.165 m nose bulkhead) -->
      <body name="head_neck" pos="0.165 0 -0.024">
        <joint name="head_pitch_joint" type="hinge" axis="0 -1 0" range="-0.50 0.50" limited="true" damping="0.03"/>
        <joint name="head_roll_joint" type="hinge" axis="1 0 0" range="-0.50 0.50" limited="true" damping="0.03"/>
        <inertial pos="0.03 0 0" mass="0.042" diaginertia="0.00004 0.00005 0.00005"/>
        <geom name="head_geom" class="mech_visual" mesh="m_head" material="mat_head_gold"/>
        <geom name="head_col" class="collision_prim" type="sphere" size="0.024" pos="0.03 0 0" rgba="0 0 0 0" contype="2" conaffinity="1"/>
      </body>

      <!-- Dynamic XT60 Silicon Leads + 145 g Sliding 3S LiPo -->
      <site name="esc_pad_pos" pos="-0.004 +0.005 -0.022" size="0.002"/>
      <site name="esc_pad_neg" pos="-0.004 -0.005 -0.022" size="0.002"/>
      <site name="cable_loop_pos" pos="-0.026 +0.012 -0.070" size="0.002"/>
      <site name="cable_loop_neg" pos="-0.026 -0.012 -0.070" size="0.002"/>
      <body name="battery_3s" pos="-0.072 0 -0.042">
        <joint name="battery_slide_joint" type="slide" axis="1 0 0" range="-0.014 0.014" limited="true" damping="2.0"/>
        <inertial pos="0 0 0" mass="0.145" diaginertia="0.00009 0.00009 0.00009"/>
        <geom name="lipo_geom" class="mech_visual" mesh="m_battery" material="mat_lipo"/>
        <site name="bat_xt60_pos" pos="+0.036 +0.006 0" size="0.002"/>
        <site name="bat_xt60_neg" pos="+0.036 -0.006 0" size="0.002"/>
      </body>

      <!-- Body-Attached 3-DOF Raptor Fan Tail (Gimbal at X = -0.272 m -> 320 mm aft RLE!) -->
      <body name="tail_gimbal" pos="-0.272 0 -0.008">
        <joint name="tail_yaw_joint" type="hinge" axis="0 0 -1" range="-0.38 0.38" limited="true" damping="0.03"/>
        <joint name="tail_pitch_joint" type="hinge" axis="0 -1 0" range="-0.46 0.46" limited="true" damping="0.04"/>
        <inertial pos="-0.09 0 0" mass="0.022" diaginertia="0.00008 0.00006 0.00012"/>
        <geom name="tail_c_geom" class="mech_visual" mesh="m_tail_c" material="mat_wing_brown"/>
        <geom name="tail_col" class="collision_prim" type="capsule" fromto="-0.02 0 0 -0.18 0 0" size="0.010" rgba="0 0 0 0" contype="2" conaffinity="1"/>
        <body name="tail_fan_l" pos="-0.015 +0.008 0">
          <joint name="tail_spread_l_joint" type="hinge" axis="0 0 -1" range="-0.05 0.42" limited="true" damping="0.02"/>
          <inertial pos="-0.08 +0.04 0" mass="0.005" diaginertia="0.00002 0.00002 0.00003"/>
          <geom name="tail_l_geom" class="mech_visual" mesh="m_tail_l" material="mat_wing_tip"/>
        </body>
        <body name="tail_fan_r" pos="-0.015 -0.008 0">
          <joint name="tail_spread_r_joint" type="hinge" axis="0 0 1" range="-0.05 0.42" limited="true" damping="0.02"/>
          <inertial pos="-0.08 -0.04 0" mass="0.005" diaginertia="0.00002 0.00002 0.00003"/>
          <geom name="tail_r_geom" class="mech_visual" mesh="m_tail_r" material="mat_wing_tip"/>
        </body>
      </body>

{chr(10).join(bays)}

{chr(10).join(legs)}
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
{chr(10).join(leg_tendons)}
  </tendon>

  <equality>
    <joint name="eq_s1_l" joint1="layshaft_l_joint" joint2="motor_l_joint" polycoef="0 -0.2000000000000000 0 0 0"/>
    <joint name="eq_s2_l" joint1="crank_l_joint" joint2="layshaft_l_joint" polycoef="0 -0.20833333333333334 0 0 0"/>
    <joint name="eq_s1_r" joint1="layshaft_r_joint" joint2="motor_r_joint" polycoef="0 -0.2000000000000000 0 0 0"/>
    <joint name="eq_s2_r" joint1="crank_r_joint" joint2="layshaft_r_joint" polycoef="0 -0.20833333333333334 0 0 0"/>
    <connect name="eq_pin_b_l" body1="conrod_l" body2="rocker_l" anchor="0 0 0.065000"/>
    <connect name="eq_pin_b_r" body1="conrod_r" body2="rocker_r" anchor="0 0 0.065000"/>
    <joint name="eq_fold_sym" joint1="wrist_fold_r_joint" joint2="wrist_fold_l_joint" polycoef="0 1 0 0 0"/>
    <joint name="eq_alula_sym" joint1="alula_r_joint" joint2="alula_l_joint" polycoef="0 1 0 0 0"/>
    <joint name="eq_tail_spr" joint1="tail_spread_r_joint" joint2="tail_spread_l_joint" polycoef="0 1 0 0 0"/>
  </equality>

  <!-- Native MuJoCo Control Interface:
       0-4 = High-level Pilot Commands (Forward/Throttle, Turn Roll, Climb Pitch, Jump Launch, SlowMo)
       5-19 = Physical Servos (Battery CG, Wing Morph, 3-DOF Tail, Head Gimbal, RAVEN Leg Joints L/R) -->
  <actuator>
    <general name="Fwd_Throttle (0..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>
    <general name="Turn_Roll (-1..+1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="-1 1"/>
    <general name="Climb_Pitch (-1..+1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="-1 1"/>
    <general name="Jump_Launch (0 or 1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0 1"/>
    <general name="SlowMo (0.05..1)" joint="motor_l_joint" gainprm="0 0 0" ctrllimited="true" ctrlrange="0.05 1"/>

    <position name="Battery_CG_m" joint="battery_slide_joint" kp="1600" kv="32" ctrllimited="true" ctrlrange="-0.014 0.014"/>
    <position name="Wrist_Fold" joint="wrist_fold_l_joint" kp="12" kv="0.8" ctrllimited="true" ctrlrange="0 0.48"/>
    <position name="Root_Twist_L" joint="twist_l_joint" kp="6" kv="0.4" ctrllimited="true" ctrlrange="-0.22 0.22"/>
    <position name="Root_Twist_R" joint="twist_r_joint" kp="6" kv="0.4" ctrllimited="true" ctrlrange="-0.22 0.22"/>
    <position name="Alula_Slot" joint="alula_l_joint" kp="3.5" kv="0.25" ctrllimited="true" ctrlrange="0 0.44"/>

    <position name="Tail_Pitch" joint="tail_pitch_joint" kp="6" kv="0.4" ctrllimited="true" ctrlrange="-0.44 0.44"/>
    <position name="Tail_Yaw" joint="tail_yaw_joint" kp="6" kv="0.4" ctrllimited="true" ctrlrange="-0.36 0.36"/>
    <position name="Tail_Spread" joint="tail_spread_l_joint" kp="4" kv="0.3" ctrllimited="true" ctrlrange="0 0.40"/>
    <position name="Head_Pitch" joint="head_pitch_joint" kp="2.5" kv="0.2" ctrllimited="true" ctrlrange="-0.48 0.48"/>
    <position name="Head_Roll" joint="head_roll_joint" kp="2.5" kv="0.2" ctrllimited="true" ctrlrange="-0.48 0.48"/>

    <!-- Stiff RAVEN Leg Servos (strong enough to support 0.950 kg crouched & launch explosive 5.8m+ climb!) -->
    <position name="Hip_L" joint="hip_l_joint" kp="34.0" kv="1.10" ctrllimited="true" ctrlrange="-1.25 1.15"/>
    <position name="Knee_L" joint="knee_l_joint" kp="34.0" kv="1.10" ctrllimited="true" ctrlrange="-0.35 1.75"/>
    <position name="Ankle_L" joint="ankle_l_joint" kp="14.0" kv="0.55" ctrllimited="true" ctrlrange="-1.20 1.10"/>
    <position name="Hip_R" joint="hip_r_joint" kp="34.0" kv="1.10" ctrllimited="true" ctrlrange="-1.25 1.15"/>
    <position name="Knee_R" joint="knee_r_joint" kp="34.0" kv="1.10" ctrllimited="true" ctrlrange="-0.35 1.75"/>
    <position name="Ankle_R" joint="ankle_r_joint" kp="14.0" kv="0.55" ctrllimited="true" ctrlrange="-1.20 1.10"/>
    <position name="Talon_Grip_L" joint="talon_grip_l_joint" kp="2.0" kv="0.1" ctrllimited="true" ctrlrange="-0.15 0.95"/>
    <position name="Talon_Grip_R" joint="talon_grip_r_joint" kp="2.0" kv="0.1" ctrllimited="true" ctrlrange="-0.15 0.95"/>
  </actuator>
</mujoco>
"""
    out_path.write_text(xml, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    meshes = build_all_full_bird_meshes()
    for name, p in meshes.items():
        print(f"Generated M3 mesh: {name} ({p.stat().st_size} bytes)")
    mjcf = write_full_bird_mjcf()
    print(f"Generated M3 MJCF: {mjcf}")
