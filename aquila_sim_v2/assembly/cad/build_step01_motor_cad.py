"""
Step 1 CAD Generator: Sunnysky X2830-1000KV Brushless Outrunner on Aluminum Test Stand.
Run via Blender 5.2 LTS:
  blender --background --python aquila_sim_v2/assembly/cad/build_step01_motor_cad.py

Outputs individual part .obj meshes in MuJoCo body coordinates (+X Forward, +Y Left, +Z Up)
centered on the motor shaft centerline, plus a studio verification render PNG.
"""
from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ASSEMBLY_DIR = Path(__file__).resolve().parents[1]
SIM_ROOT = ASSEMBLY_DIR.parent
MESH_DIR = ASSEMBLY_DIR / "meshes" / "motor"
RENDER_DIR = SIM_ROOT / "renders" / "assembly"

ROT_TO_X = Matrix.Rotation(math.pi / 2.0, 4, "Y")


def _clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _make_mat(name: str, rgba: tuple[float, float, float, float], metallic: float, roughness: float) -> bpy.types.Material:
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def _to_obj(name: str, bm: bmesh.types.BMesh, mat: bpy.types.Material, col: bpy.types.Collection) -> bpy.types.Object:
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    col.objects.link(obj)
    mod = obj.modifiers.new(name="EdgeSplit", type="EDGE_SPLIT")
    mod.split_angle = math.radians(32.0)
    return obj


def _export_obj(obj: bpy.types.Object, filepath: Path) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.obj_export(
        filepath=str(filepath),
        export_selected_objects=True,
        apply_modifiers=True,
        export_materials=False,
        export_normals=True,
        export_uv=False,
        forward_axis="Y",
        up_axis="Z",
    )


def build_and_export() -> None:
    _clear_scene()
    MESH_DIR.mkdir(parents=True, exist_ok=True)
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    col = bpy.context.scene.collection

    mats = {
        "stand": _make_mat("Bench_Dark_Alu", (0.16, 0.18, 0.22, 1.0), 0.75, 0.35),
        "alu": _make_mat("Motor_Mount_7075", (0.76, 0.79, 0.84, 1.0), 0.94, 0.22),
        "copper": _make_mat("Stator_Copper", (0.78, 0.34, 0.10, 1.0), 0.95, 0.24),
        "bell": _make_mat("Rotor_Bell_Gunmetal", (0.12, 0.13, 0.16, 1.0), 0.90, 0.24),
        "stripe": _make_mat("Rotor_Index_Cyan", (0.10, 0.72, 0.98, 1.0), 0.35, 0.28),
        "shaft": _make_mat("Shaft_Steel", (0.50, 0.54, 0.60, 1.0), 0.94, 0.22),
    }

    # Motor axis along +X: rear mount at x = -15 mm, front bell face at x = +12 mm, shaft tip at x = +28 mm
    # 1. Test Bench Aluminum Stand (relative to motor center at (0, 0, 0), bench floor at z = -0.045 m)
    bm_stand = bmesh.new()
    bmesh.ops.create_cube(bm_stand, size=1.0, matrix=Matrix.Translation((0.0, 0.0, -0.042)) @ Matrix.Diagonal((0.080, 0.070, 0.006, 1.0)))
    bmesh.ops.create_cube(bm_stand, size=1.0, matrix=Matrix.Translation((-0.020, 0.0, -0.018)) @ Matrix.Diagonal((0.006, 0.042, 0.048, 1.0)))
    bmesh.ops.bevel(bm_stand, geom=list(bm_stand.edges), offset=0.0006, segments=2, affect="EDGES")
    obj_stand = _to_obj("Motor_Bench_Stand", bm_stand, mats["stand"], col)

    # 2. Fixed Rear Aluminum Cross-Mount + M3 Screws
    bm_mount = bmesh.new()
    bmesh.ops.create_cone(
        bm_mount, cap_ends=True, cap_tris=False, segments=36,
        radius1=0.016, radius2=0.016, depth=0.004,
        matrix=Matrix.Translation((-0.015, 0.0, 0.0)) @ ROT_TO_X,
    )
    for k in range(4):
        ang = math.pi / 4.0 + k * math.pi / 2.0
        py, pz = 0.0095 * math.cos(ang), 0.0095 * math.sin(ang)
        bmesh.ops.create_cone(
            bm_mount, cap_ends=True, cap_tris=False, segments=16,
            radius1=0.0022, radius2=0.0022, depth=0.003,
            matrix=Matrix.Translation((-0.018, py, pz)) @ ROT_TO_X,
        )
    obj_mount = _to_obj("Motor_Alu_Mount", bm_mount, mats["alu"], col)

    # 3. Fixed 12-Pole Copper Stator Windings (x = -12 mm .. +2 mm)
    bm_cu = bmesh.new()
    bmesh.ops.create_cone(
        bm_cu, cap_ends=True, cap_tris=False, segments=28,
        radius1=0.011, radius2=0.011, depth=0.014,
        matrix=Matrix.Translation((-0.005, 0.0, 0.0)) @ ROT_TO_X,
    )
    for i in range(12):
        ang = 2.0 * math.pi * i / 12.0
        r_pole = 0.0124
        mat = (
            Matrix.Translation((-0.005, r_pole * math.cos(ang), r_pole * math.sin(ang)))
            @ Matrix.Rotation(ang, 4, "X")
            @ Matrix.Diagonal((0.013, 0.0034, 0.0034, 1.0))
        )
        bmesh.ops.create_cube(bm_cu, size=1.0, matrix=mat)
    obj_cu = _to_obj("Motor_Copper_Stator", bm_cu, mats["copper"], col)

    # 4. Rotating Ventilated Outrunner Bell (OD = 35 mm, x = -12.5 mm .. +11.5 mm)
    bm_bell = bmesh.new()
    segs = 40
    r_in, r_out = 0.0156, 0.0175
    x0, x1 = -0.0125, 0.0075
    vf0, vb0, vf1, vb1 = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        vf0.append(bm_bell.verts.new((x0, r_in * ca, r_in * sa)))
        vb0.append(bm_bell.verts.new((x1, r_in * ca, r_in * sa)))
        vf1.append(bm_bell.verts.new((x0, r_out * ca, r_out * sa)))
        vb1.append(bm_bell.verts.new((x1, r_out * ca, r_out * sa)))
    for i in range(segs):
        j = (i + 1) % segs
        bm_bell.faces.new((vf1[j], vf1[i], vf0[i], vf0[j]))
        bm_bell.faces.new((vb0[j], vb0[i], vb1[i], vb1[j]))
        bm_bell.faces.new((vf1[i], vf1[j], vb1[j], vb1[i]))
        bm_bell.faces.new((vf0[j], vf0[i], vb0[i], vb0[j]))

    # Beveled front nose hub + 5 gunmetal cooling spokes (Spoke #0 at +Z 90 deg is rendered cleanly in bm_stripe)
    bmesh.ops.create_cone(
        bm_bell, cap_ends=True, cap_tris=False, segments=32,
        radius1=0.0095, radius2=0.0072, depth=0.0055,
        matrix=Matrix.Translation((0.0098, 0.0, 0.0)) @ ROT_TO_X,
    )
    for k in range(1, 6):
        ang = (math.pi / 2.0) + 2.0 * math.pi * k / 6.0
        mat = (
            Matrix.Translation((0.0085, 0.0124 * math.cos(ang), 0.0124 * math.sin(ang)))
            @ Matrix.Rotation(ang, 4, "X")
            @ Matrix.Diagonal((0.0032, 0.0082, 0.0034, 1.0))
        )
        bmesh.ops.create_cube(bm_bell, size=1.0, matrix=mat)
    obj_bell = _to_obj("Motor_Rotor_Bell", bm_bell, mats["bell"], col)

    # 5. Clean Precision Cyan Rotation Indicators (Spoke #0 at +Z 90 deg + Flush Outer Stripe + Flush Shaft Keyway Mark)
    bm_stripe = bmesh.new()
    # (a) Anodized Spoke #0 itself (identical geometry to other 5 spokes at +Z 90 deg — zero overlap or protrusion)
    ang0 = math.pi / 2.0
    mat_spoke0 = (
        Matrix.Translation((0.0085, 0.0124 * math.cos(ang0), 0.0124 * math.sin(ang0)))
        @ Matrix.Rotation(ang0, 4, "X")
        @ Matrix.Diagonal((0.0032, 0.0082, 0.0034, 1.0))
    )
    bmesh.ops.create_cube(bm_stripe, size=1.0, matrix=mat_spoke0)
    # (b) Flush axial stripe along top outer wall of bell (+Z, aligned directly behind Spoke #0)
    bmesh.ops.create_cube(
        bm_stripe, size=1.0,
        matrix=Matrix.Translation((-0.0025, 0.0, 0.01755)) @ Matrix.Diagonal((0.0185, 0.0038, 0.0005, 1.0)),
    )
    # (c) Flush machined keyway mark along top of 4 mm steel shaft (+Z, zero protruding lug)
    bmesh.ops.create_cube(
        bm_stripe, size=1.0,
        matrix=Matrix.Translation((0.0205, 0.0, 0.00192)) @ Matrix.Diagonal((0.0130, 0.0014, 0.00045, 1.0)),
    )
    obj_stripe = _to_obj("Motor_Rotor_Marker", bm_stripe, mats["stripe"], col)

    # 6. Hardened 4.0 mm Steel Shaft (with keyway flat indicator on tip)
    bm_shaft = bmesh.new()
    bmesh.ops.create_cone(
        bm_shaft, cap_ends=True, cap_tris=False, segments=24,
        radius1=0.0020, radius2=0.0020, depth=0.044,
        matrix=Matrix.Translation((0.006, 0.0, 0.0)) @ ROT_TO_X,
    )
    obj_shaft = _to_obj("Motor_Shaft", bm_shaft, mats["shaft"], col)

    exports = [
        (obj_stand, MESH_DIR / "bench_stand.obj"),
        (obj_mount, MESH_DIR / "alu_mount.obj"),
        (obj_cu, MESH_DIR / "copper_stator.obj"),
        (obj_bell, MESH_DIR / "rotor_bell.obj"),
        (obj_stripe, MESH_DIR / "rotor_marker.obj"),
        (obj_shaft, MESH_DIR / "motor_shaft.obj"),
    ]
    for obj, path in exports:
        _export_obj(obj, path)
        print(f"Exported CAD mesh: {path} ({path.stat().st_size} bytes)")

    # Render clean studio verification image of Step 1 motor
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720

    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.16, 0.18, 0.22, 1.0)
    bg.inputs["Strength"].default_value = 1.1

    key = bpy.data.objects.new("KeyLight", bpy.data.lights.new("KeyLight", type="AREA"))
    key.data.energy = 6.0
    key.data.size = 0.25
    key.location = (0.18, -0.18, 0.22)
    key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(key)

    fill = bpy.data.objects.new("FillLight", bpy.data.lights.new("FillLight", type="AREA"))
    fill.data.energy = 2.5
    fill.data.size = 0.30
    fill.location = (-0.15, 0.20, 0.12)
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(fill)

    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Cam", cam_data)
    cam.location = (0.095, -0.095, 0.055)
    cam.rotation_euler = (Vector((0.004, 0.0, -0.005)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    col.objects.link(cam)
    scene.camera = cam

    render_out = RENDER_DIR / "step01_motor_cad.png"
    scene.render.filepath = str(render_out)
    bpy.ops.render.render(write_still=True)
    print(f"Rendered verification plate: {render_out}")


if __name__ == "__main__":
    build_and_export()
