"""
Stage 4 Alpine Cliff-to-Valley World Builder:
Places the verified Stage 3 integrated eagle (`85` CAD meshes, `0.950 kg` exact)
atop a 36 m Alpine cliff overlook facing a 450 m valley floor with natural pine trees,
cliff boulders, distance-marked landing strip, oak perch rail, and visible thermal updraft rings.
Generates `aquila_sim_v2/assembly/mjcf/stage4_cliff_bird.xml`.
"""
from __future__ import annotations

import math
from pathlib import Path

from aquila_sim_v2.core.environment import EnvironmentModel
from .build_m1_drivetrain_cad import ASSEMBLY_DIR, _write_obj
from .build_m3_full_bird_cad import M3_MESH_DIR, _save_grayscale_png, build_all_full_bird_meshes
from .build_stage3_integrated_bench import (
    assemble_integrated_eagle_mjcf,
    build_all_stage3_meshes,
)


def _write_stage4_sheer_heightmap() -> Path:
    """Emit crisp 257x257 spawn-cliff-only PNG (`stage4_cliff_heightmap.png`, 0.0 m flat plain everywhere else)."""
    import numpy as np

    n_grid = 257
    half_ext = 450.0
    z_max = 45.0
    xs = np.linspace(-half_ext, half_ext, n_grid)
    ys = np.linspace(half_ext, -half_ext, n_grid)
    hm = np.zeros((n_grid, n_grid), dtype=np.uint8)
    for iy, y in enumerate(ys):
        for ix, x in enumerate(xs):
            h_m = EnvironmentModel.stage4_sheer_valley_height_m(float(x), float(y))
            hm[iy, ix] = int(round(max(0.0, min(1.0, h_m / z_max)) * 255.0))
    p_hf = M3_MESH_DIR / "stage4_cliff_heightmap.png"
    _save_grayscale_png(p_hf, hm, n_grid, n_grid)
    return p_hf


def _alpine_landmark_geoms() -> str:
    """Place deterministic spawn-cliff deck edge stones & flush plain runway distance markers (zero trees/hills)."""
    geoms: list[str] = []

    # Visual cliff-edge stones & runway guide markers on Z=36.0m spawn plateau
    for x_m in (-1.0, +0.2, +1.4, +2.6, +3.4):
        for s_y in (-1.0, +1.0):
            geoms.append(
                f'    <geom name="deck_mk_{x_m:+.1f}_{s_y:+.0f}" type="box" size="0.18 0.08 0.012" '
                f'pos="{x_m:.2f} {s_y * 1.45:.2f} 36.004" material="mat_cliff_edge" contype="0" conaffinity="0" group="1"/>'
            )

    # Flush distance cross-stripes along the Z=0.0m plain landing strip (X = +50..+350 m) so ground speed reads clearly
    for x_tick in range(50, 351, 25):
        geoms.append(
            f'    <geom name="strip_tick_{x_tick}" type="box" size="0.45 4.2 0.002" '
            f'pos="{x_tick:.1f} 0 0.0015" material="mat_cliff_edge" contype="0" conaffinity="0" group="1"/>'
        )

    return "\n".join(geoms)


def _flat_runway_geoms() -> str:
    """Place flush non-colliding runway strips and 25 m distance stripes on flat Z=0.0 m open land."""
    geoms: list[str] = [
        '    <geom name="flat_strip_main" type="box" size="450.0 5.0 0.002" pos="150.0 0 0.001" material="mat_runway" contype="0" conaffinity="0" group="1"/>',
    ]
    for x_tick in range(-250, 601, 25):
        w_stripe = 0.55 if x_tick == 0 else 0.35
        geoms.append(
            f'    <geom name="flat_tick_{x_tick}" type="box" size="{w_stripe:.2f} 4.8 0.002" '
            f'pos="{x_tick:.1f} 0 0.002" material="mat_cliff_edge" contype="0" conaffinity="0" group="1"/>'
        )
    for y_side in (-4.8, +4.8):
        geoms.append(
            f'    <geom name="flat_edge_{y_side:+.1f}" type="box" size="450.0 0.14 0.002" '
            f'pos="150.0 {y_side:.1f} 0.002" material="mat_cliff_edge" contype="0" conaffinity="0" group="1"/>'
        )
    return "\n".join(geoms)


def _apply_daylight_defaults(xml_path: Path, stat_center_z: float) -> None:
    """Inline daylight skybox defaults + tight camera clip extent onto generated Stage 4 MJCF."""
    defaults_text = (ASSEMBLY_DIR / "mjcf" / "aquila_defaults.xml").read_text(encoding="utf-8")
    defaults_day = (
        defaults_text.replace("<mujoco>", "")
        .replace("</mujoco>", "")
        .replace('<compiler angle="radian" inertiafromgeom="false"/>', "")
        .replace('rgb1="0.13 0.16 0.21" rgb2="0.04 0.05 0.07"', 'rgb1="0.44 0.72 0.96" rgb2="0.88 0.95 1.00"')
    )
    txt = xml_path.read_text(encoding="utf-8")
    txt = txt.replace('<compiler meshdir="../meshes"/>', '<compiler angle="radian" inertiafromgeom="false" meshdir="../meshes"/>')
    txt = txt.replace(
        '<include file="aquila_defaults.xml"/>',
        defaults_day + f'\n  <statistic extent="3.0" center="0 0 {stat_center_z:.2f}"/>',
    )
    xml_path.write_text(txt, encoding="utf-8")


def write_stage4_flat_mjcf(mjcf_out: Path | None = None) -> Path:
    """Build Stage 3 eagle atop pure flat open ground (zero trees, zero mountains) -> `stage4_flat_bird.xml`."""
    build_all_stage3_meshes()
    build_all_full_bird_meshes()

    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "stage4_flat_bird.xml")
    world_assets = """    <texture name="terrain_tex" type="2d" builtin="checker" rgb1="0.24 0.39 0.21" rgb2="0.20 0.33 0.17" width="256" height="256" mark="edge" markrgb="0.33 0.48 0.28"/>
    <material name="mat_terrain" texture="terrain_tex" texrepeat="240 240" reflectance="0.04"/>
    <material name="mat_cliff_edge" rgba="0.78 0.72 0.56 1" specular="0.10" shininess="0.12"/>
    <material name="mat_runway" rgba="0.26 0.29 0.34 1" specular="0.10" shininess="0.12"/>"""

    world_body = f"""    <light pos="60 -80 140" dir="-0.38 0.48 -0.79" diffuse="0.98 0.96 0.92" castshadow="true"/>
    <light pos="-40 60 80" dir="0.35 -0.45 -0.75" diffuse="0.38 0.40 0.46" castshadow="false"/>
    <!-- Pure Flat Straight Land (Infinite Z=0.0 m plane, zero trees, zero mountains) -->
    <geom name="flat_ground" type="plane" size="1200 1200 0.05" pos="0 0 0" material="mat_terrain" condim="4" friction="1.5 0.02 0.005" contype="3" conaffinity="3"/>
{_flat_runway_geoms()}"""

    xml_path = assemble_integrated_eagle_mjcf(
        model_name="stage4_flat_bird",
        mjcf_out=out_path,
        world_assets=world_assets,
        world_body=world_body,
        spawn_pos=(0.0, 0.0, 0.286),
        zfar=600.0,
        shadowclip=3.0,
        wind_actuator_label="Head_Wind_mps (0..8)",
        wind_ctrl_range="0 8",
    )
    _apply_daylight_defaults(xml_path, stat_center_z=0.25)
    return xml_path


def write_stage4_cliff_mjcf(mjcf_out: Path | None = None) -> Path:
    """Build all Stage 3 eagle + Spawn-Cliff-Only Plain World meshes and emit `stage4_cliff_bird.xml`."""
    build_all_stage3_meshes()
    build_all_full_bird_meshes()
    _write_stage4_sheer_heightmap()

    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "stage4_cliff_bird.xml")
    world_assets = """    <texture name="terrain_tex" type="2d" builtin="checker" rgb1="0.24 0.39 0.21" rgb2="0.20 0.33 0.17" width="256" height="256" mark="edge" markrgb="0.33 0.48 0.28"/>
    <material name="mat_terrain" texture="terrain_tex" texrepeat="240 240" reflectance="0.04"/>
    <material name="mat_cliff" rgba="0.44 0.40 0.35 1" specular="0.08" shininess="0.10"/>
    <material name="mat_cliff_edge" rgba="0.72 0.62 0.42 1" specular="0.10" shininess="0.12"/>
    <material name="mat_runway" rgba="0.28 0.30 0.34 1" specular="0.10" shininess="0.12"/>"""

    world_body = f"""    <light pos="60 -80 140" dir="-0.38 0.48 -0.79" diffuse="0.98 0.96 0.92" castshadow="true"/>
    <light pos="-40 60 80" dir="0.35 -0.45 -0.75" diffuse="0.38 0.40 0.46" castshadow="false"/>
    <!-- Pure Flat Plain Z=0.0m Ground everywhere outside the Spawn Cliff (-30<=X<=+4, |Y|<=12, Z=36.0m) -->
    <geom name="flat_ground" type="plane" size="1200 1200 0.05" pos="0 0 0" material="mat_terrain" condim="4" friction="1.5 0.02 0.005" contype="3" conaffinity="3"/>
    <geom name="cliff_plateau" type="box" size="17.0 12.0 0.09" pos="-13.0 0 35.91" material="mat_cliff" condim="4" friction="1.6 0.02 0.005" contype="3" conaffinity="3"/>
    <geom name="cliff_base_wall" type="box" size="16.5 12.0 17.91" pos="-13.5 0 17.91" material="mat_cliff" condim="4" friction="1.6 0.02 0.005" contype="3" conaffinity="3"/>
    <geom name="cliff_edge_curb" type="box" size="0.18 11.8 0.014" pos="3.82 0 36.004" material="mat_cliff_edge" contype="0" conaffinity="0" group="1"/>
    <geom name="valley_runway" type="box" size="250.0 4.5 0.002" pos="255.0 0 0.001" material="mat_runway" contype="0" conaffinity="0" group="1"/>
{_alpine_landmark_geoms()}"""

    # Spawn bird cleanly on solid cliff deck 1.50 m back from sheer cliff drop (X=+4.0 m)
    xml_path = assemble_integrated_eagle_mjcf(
        model_name="stage4_cliff_bird",
        mjcf_out=out_path,
        world_assets=world_assets,
        world_body=world_body,
        spawn_pos=(2.50, 0.0, 36.286),
        zfar=600.0,
        shadowclip=3.0,
        wind_actuator_label="Ridge_Wind_mps (0..8)",
        wind_ctrl_range="0 8",
    )
    _apply_daylight_defaults(xml_path, stat_center_z=36.25)
    return xml_path


def write_stage4_gimbal_mjcf(mjcf_out: Path | None = None) -> Path:
    """Build full Stage 3 eagle mounted on a non-colliding Center Gimbal Lab Stand (`stage4_gimbal_bird.xml`)."""
    build_all_stage3_meshes()
    build_all_full_bird_meshes()

    out_path = mjcf_out or (ASSEMBLY_DIR / "mjcf" / "stage4_gimbal_bird.xml")
    world_assets = """    <texture name="lab_floor_tex" type="2d" builtin="checker" rgb1="0.86 0.88 0.91" rgb2="0.78 0.81 0.85" width="256" height="256" mark="edge" markrgb="0.62 0.66 0.72"/>
    <material name="mat_lab_floor" texture="lab_floor_tex" texrepeat="60 60" reflectance="0.06"/>
    <material name="mat_stand_base" rgba="0.18 0.20 0.24 1" specular="0.35" shininess="0.45"/>
    <material name="mat_stand_post" rgba="0.56 0.60 0.66 1" specular="0.65" shininess="0.75"/>
    <material name="mat_stand_pivot" rgba="0.84 0.64 0.18 1" specular="0.75" shininess="0.80"/>"""

    world_body = """    <light pos="2.5 -3.0 4.5" dir="-0.40 0.48 -0.78" diffuse="0.98 0.97 0.94" castshadow="true"/>
    <light pos="-2.5 2.5 3.2" dir="0.50 -0.50 -0.70" diffuse="0.45 0.48 0.54" castshadow="false"/>
    <!-- Clean Empty Lab Floor (zero cliff, trees, or outdoor terrain) -->
    <geom name="lab_floor" type="plane" size="25 25 0.05" pos="0 0 0" material="mat_lab_floor" condim="4" friction="1.4 0.02 0.005" contype="3" conaffinity="3"/>
    <!-- Non-colliding Center Gimbal Test Stand (supports eagle CoM at Z=0.85 m; Pitch/Roll/Yaw free) -->
    <body name="gimbal_stand" pos="0 0 0">
      <geom name="stand_base" type="cylinder" size="0.24 0.014" pos="-0.06 0 0.014" material="mat_stand_base" contype="0" conaffinity="0" group="1"/>
      <geom name="stand_post" type="cylinder" size="0.018 0.36" pos="-0.14 0 0.38" material="mat_stand_post" contype="0" conaffinity="0" group="1"/>
      <geom name="stand_arm" type="capsule" fromto="-0.14 0 0.74 0 0 0.85" size="0.013" material="mat_stand_post" contype="0" conaffinity="0" group="1"/>
      <geom name="stand_gimbal_ring" type="cylinder" size="0.030 0.006" pos="0 0 0.85" euler="1.5708 0 0" material="mat_stand_base" contype="0" conaffinity="0" group="1"/>
      <geom name="stand_gimbal_pivot" type="sphere" size="0.016" pos="0 0 0.85" material="mat_stand_pivot" contype="0" conaffinity="0" group="1"/>
    </body>"""

    xml_path = assemble_integrated_eagle_mjcf(
        model_name="stage4_gimbal_bird",
        mjcf_out=out_path,
        world_assets=world_assets,
        world_body=world_body,
        spawn_pos=(0.0, 0.0, 0.85),
        zfar=60.0,
        shadowclip=2.5,
        wind_actuator_label="Lab_Wind_mps (0..12)",
        wind_ctrl_range="0 12",
        extra_equality='    <connect name="gimbal_center_pin" body1="airframe" body2="gimbal_stand" anchor="0 0 0" solref="0.002 1.0"/>',
    )
    _apply_daylight_defaults(xml_path, stat_center_z=0.78)
    return xml_path


if __name__ == "__main__":
    mjcf = write_stage4_cliff_mjcf()
    mjcf_flat = write_stage4_flat_mjcf()
    mjcf_gimbal = write_stage4_gimbal_mjcf()
    print(f"Generated Stage 4 Alpine Cliff MJCF: {mjcf}")
    print(f"Generated Stage 4 Flat Land MJCF: {mjcf_flat}")
    print(f"Generated Stage 4 Gimbal Demo MJCF: {mjcf_gimbal}")
