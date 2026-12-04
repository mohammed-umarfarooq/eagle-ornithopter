"""
Generate multi-angle 3D model renders (photos) and H.264 simulation videos (.mp4)
for Project Aquila Orni-2 inside `aquila_sim_v2/renders/showcase/`.

Outputs:
  - aquila_sim_v2/renders/showcase/photos/*.png  (9 multi-angle + X-Ray/Bald/Skeleton renders)
  - aquila_sim_v2/renders/showcase/videos/*.mp4  (5 simulation showcase videos at 30 FPS)
"""

from __future__ import annotations

from collections import deque
import math
from pathlib import Path
import shutil
import subprocess
import time

import mujoco
import numpy as np

from aquila_sim_v2.assembly.physics.stage4_cliff_sim import Stage4CliffSim
from aquila_sim_v2.assembly.viewers.aero_overlay import (
    append_aero_scene_vectors,
    apply_eagle_cover_appearance,
)
from aquila_sim_v2.scripts.export_simulation_plots import _write_png_rgb

ROOT_SIM = Path(__file__).resolve().parents[1]
SHOWCASE_DIR = ROOT_SIM / "renders" / "showcase"
PHOTOS_DIR = SHOWCASE_DIR / "photos"
VIDEOS_DIR = SHOWCASE_DIR / "videos"

WIDTH = 1280
HEIGHT = 720
FPS = 30


def _find_ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH; cannot encode .mp4 videos.")
    return exe


def _smooth_camera_pos(
    prev: np.ndarray | None,
    target: np.ndarray,
    alpha: float = 0.16,
) -> np.ndarray:
    if prev is None:
        return target.copy()
    return (1.0 - alpha) * prev + alpha * target


def _render_frame(
    renderer: mujoco.Renderer,
    sim: Stage4CliffSim,
    tel,
    lookat: np.ndarray,
    distance: float,
    azimuth: float,
    elevation: float,
    *,
    show_overlay: bool = False,
    show_wind: bool = False,
    show_lidar: bool = False,
    wake: deque[tuple[np.ndarray, np.ndarray]] | None = None,
) -> np.ndarray:
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = [float(lookat[0]), float(lookat[1]), float(lookat[2])]
    cam.distance = float(distance)
    cam.azimuth = float(azimuth)
    cam.elevation = float(elevation)
    opt = mujoco.MjvOption()
    opt.flags[mujoco.mjtVisFlag.mjVIS_RANGEFINDER] = int(bool(show_lidar))
    renderer.update_scene(sim.data, camera=cam, scene_option=opt)
    if show_overlay:
        append_aero_scene_vectors(
            renderer.scene,
            sim,
            tel,
            show_vectors=True,
            show_wind=show_wind,
            base_ngeom=renderer.scene.ngeom,
            wake_history=wake,
        )
    return renderer.render()


def export_model_photos() -> list[Path]:
    """Render 9 multi-angle, livery, and X-Ray/Skeleton photos of the final Stage 4 eagle."""
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    sim = Stage4CliffSim(world="flat")
    # Settle calmly on flat ground so wings and legs are in natural standing posture
    for _ in range(300):
        sim.step(cmd_throttle=0.0, aero_div=4, skip_wingspan=True)
    tel = sim.step(cmd_throttle=0.0, aero_div=4)

    bird_pos = np.asarray(tel.pos_world, dtype=float)
    look_center = np.array([bird_pos[0], bird_pos[1], max(0.20, bird_pos[2] - 0.01)], dtype=float)

    renderer = mujoco.Renderer(sim.model, height=HEIGHT, width=WIDTH)
    saved: list[Path] = []

    shots = [
        # (filename, cover_mode, livery, dist, azim, elev, look_offset)
        ("01_front_covered_golden.png", "COVERED", "GOLDEN", 1.35, 0.0, -8.0, [0.0, 0.0, 0.0]),
        ("02_side_right_covered_golden.png", "COVERED", "GOLDEN", 1.35, 90.0, -6.0, [0.0, 0.0, 0.0]),
        ("03_side_left_covered_golden.png", "COVERED", "GOLDEN", 1.35, -90.0, -6.0, [0.0, 0.0, 0.0]),
        ("04_rear_covered_golden.png", "COVERED", "GOLDEN", 1.35, 180.0, -10.0, [0.0, 0.0, 0.0]),
        ("05_top_covered_golden.png", "COVERED", "GOLDEN", 1.75, 90.0, -88.0, [0.0, 0.0, 0.0]),
        ("06_3quarter_front_golden.png", "COVERED", "GOLDEN", 1.40, 42.0, -16.0, [0.0, 0.0, 0.0]),
        ("07_3quarter_bald_eagle.png", "COVERED", "BALD", 1.40, -42.0, -16.0, [0.0, 0.0, 0.0]),
        ("08_xray_side_internals.png", "XRAY", "GOLDEN", 0.72, 90.0, -4.0, [0.02, 0.0, 0.0]),
        ("09_skeleton_3quarter.png", "SKELETON", "GOLDEN", 1.15, 48.0, -16.0, [0.0, 0.0, 0.0]),
    ]

    try:
        for fname, cover, livery, dist, azim, elev, off in shots:
            apply_eagle_cover_appearance(sim.model, cover_mode=cover, livery=livery)
            rgb = _render_frame(
                renderer,
                sim,
                tel,
                look_center + np.asarray(off, dtype=float),
                dist,
                azim,
                elev,
            )
            out = PHOTOS_DIR / fname
            _write_png_rgb(out, rgb)
            saved.append(out)
            print(f"[photo] {out.name}")

        # Full 1.50 m wingspan spread flight shots (cliff launch mid-air)
        sim_air = Stage4CliffSim(world="cliff")
        apply_eagle_cover_appearance(sim_air.model, cover_mode="COVERED", livery="GOLDEN")
        for _ in range(7500):
            tel_air = sim_air.step(cmd_throttle=0.84, cmd_turn=0.0, cmd_pitch=0.05, aero_div=4, skip_wingspan=True)
        for _ in range(1500):
            tel_air = sim_air.step(cmd_throttle=0.82, cmd_turn=0.0, cmd_pitch=0.05, aero_div=4)
            if tel_air.mode == "AIR_FLAP" and tel_air.wingspan_m > 1.43 and abs(tel_air.roll_deg) < 6.0:
                break
        renderer_air = mujoco.Renderer(sim_air.model, height=HEIGHT, width=WIDTH)
        try:
            air_pos = np.asarray(tel_air.pos_world, dtype=float)
            air_shots = [
                ("10_top_wings_spread.png", 1.95, float(tel_air.yaw_deg) + 90.0, -86.0),
                ("11_front_3quarter_wings_spread.png", 1.65, float(tel_air.yaw_deg) + 38.0, -14.0),
            ]
            for fname, dist, azim, elev in air_shots:
                rgb = _render_frame(renderer_air, sim_air, tel_air, air_pos, dist, azim, elev)
                out = PHOTOS_DIR / fname
                _write_png_rgb(out, rgb)
                saved.append(out)
                print(f"[photo] {out.name} (span={tel_air.wingspan_m:.2f} m)")
        finally:
            renderer_air.close()
    finally:
        renderer.close()

    return saved


class _VideoWriter:
    """Pipe raw RGB24 frames directly into ffmpeg H.264 encoder."""

    def __init__(self, out_path: Path, width: int = WIDTH, height: int = HEIGHT, fps: int = FPS) -> None:
        self.out_path = out_path
        ffmpeg = _find_ffmpeg()
        cmd = [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-vcodec",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            f"{width}x{height}",
            "-r",
            str(fps),
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "19",
            "-preset",
            "medium",
            "-movflags",
            "+faststart",
            str(out_path),
        ]
        self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def write(self, rgb: np.ndarray) -> None:
        assert self._proc.stdin is not None
        self._proc.stdin.write(np.ascontiguousarray(rgb, dtype=np.uint8).tobytes())

    def close(self) -> None:
        if self._proc.stdin is not None:
            self._proc.stdin.close()
        rc = self._proc.wait()
        if rc != 0:
            raise RuntimeError(f"ffmpeg failed with code {rc} for {self.out_path}")


def _record_video(
    out_name: str,
    world: str,
    duration_s: float,
    step_fn,
    *,
    cover_mode: str = "COVERED",
    livery: str = "GOLDEN",
    show_overlay: bool = False,
    show_wind: bool = False,
    cam_dist: float = 1.75,
    cam_azim_fn=None,
    cam_elev: float = -14.0,
) -> Path:
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = VIDEOS_DIR / out_name
    sim = Stage4CliffSim(world=world)
    apply_eagle_cover_appearance(sim.model, cover_mode=cover_mode, livery=livery)

    renderer = mujoco.Renderer(sim.model, height=HEIGHT, width=WIDTH)
    writer = _VideoWriter(out_path)
    wake: deque[tuple[np.ndarray, np.ndarray]] = deque(maxlen=42)

    n_frames = int(round(duration_s * FPS))
    # 2000 Hz physics / 30 Hz video -> 66 or 67 steps per frame (66.67 avg)
    look_smooth: np.ndarray | None = None

    try:
        for f_idx in range(n_frames):
            t_s = f_idx / float(FPS)
            substeps = 67 if (f_idx % 3 != 0) else 66
            tel = step_fn(sim, f_idx, t_s, substeps)

            bird_pos = np.asarray(tel.pos_world, dtype=float)
            target = np.array([bird_pos[0], bird_pos[1], max(0.18, bird_pos[2])], dtype=float)
            look_smooth = _smooth_camera_pos(look_smooth, target, alpha=0.18)

            azim = cam_azim_fn(tel, t_s) if cam_azim_fn is not None else (float(tel.yaw_deg) + 135.0)
            rgb = _render_frame(
                renderer,
                sim,
                tel,
                look_smooth,
                cam_dist,
                azim,
                cam_elev,
                show_overlay=show_overlay,
                show_wind=show_wind,
                wake=wake if show_overlay else None,
            )
            writer.write(rgb)
    finally:
        writer.close()
        renderer.close()

    print(f"[video] {out_path.name} ({duration_s:.1f}s @ {FPS} FPS)")
    return out_path


def export_simulation_videos() -> list[Path]:
    """Record 5 showcase .mp4 videos covering takeoff, flapping, swooping, gliding/turns/autoland, ground & X-Ray."""
    saved: list[Path] = []

    # 1. Ground wing-thrust takeoff & climb (flat world)
    def _step_takeoff(sim: Stage4CliffSim, f_idx: int, t_s: float, substeps: int):
        if f_idx == 15:  # 0.5 s: trigger natural wing-thrust takeoff
            sim.start_wing_takeoff()
        return sim.step_frame(substeps=substeps, aero_div=4)

    saved.append(
        _record_video(
            "01_ground_takeoff_and_climb.mp4",
            world="flat",
            duration_s=9.0,
            step_fn=_step_takeoff,
            cam_dist=1.85,
            cam_azim_fn=lambda tel, t: float(tel.yaw_deg) + 125.0,
            cam_elev=-12.0,
        )
    )

    # 2. Cliff launch, active flapping climb, M-swoop dive & pull-up recovery
    def _step_swoop(sim: Stage4CliffSim, f_idx: int, t_s: float, substeps: int):
        if t_s < 1.2:
            sim.data.ctrl[0] = 0.85
            sim.data.ctrl[1] = 0.0
            sim.data.ctrl[2] = 0.0
        elif t_s < 3.4:
            sim.set_air_flap_latch(True)
            sim.data.ctrl[0] = 0.82
            sim.data.ctrl[2] = 0.25  # climb
        elif t_s < 5.6:
            sim.set_swoop_request(True)
        else:
            sim.set_swoop_request(False)
            sim.set_air_flap_latch(True)
            sim.data.ctrl[0] = 0.85
            sim.data.ctrl[2] = 0.30  # pull-up climb
        return sim.step_frame(substeps=substeps, aero_div=4)

    saved.append(
        _record_video(
            "02_cliff_flapping_and_swoop_recovery.mp4",
            world="cliff",
            duration_s=9.0,
            step_fn=_step_swoop,
            cam_dist=1.95,
            cam_azim_fn=lambda tel, t: float(tel.yaw_deg) + 135.0,
            cam_elev=-14.0,
        )
    )

    # 3. Gliding/soaring, coordinated banked turns, and Auto-Land flare-to-stand
    al_started = {"done": False}

    def _step_glide_autoland(sim: Stage4CliffSim, f_idx: int, t_s: float, substeps: int):
        if t_s < 1.2:
            sim.data.ctrl[0] = 0.82
            sim.data.ctrl[1] = 0.0
            sim.data.ctrl[2] = 0.0
        elif t_s < 3.2:
            # Glide + left bank turn
            sim.set_air_flap_latch(False)
            sim.data.ctrl[0] = 0.0
            sim.data.ctrl[1] = 0.75
            sim.data.ctrl[2] = 0.0
        elif t_s < 5.0:
            # Right bank turn
            sim.data.ctrl[0] = 0.0
            sim.data.ctrl[1] = -0.75
            sim.data.ctrl[2] = 0.0
        else:
            if not al_started["done"]:
                sim.start_autoland()
                al_started["done"] = True
        return sim.step_frame(substeps=substeps, aero_div=4)

    saved.append(
        _record_video(
            "03_gliding_banked_turns_and_autoland.mp4",
            world="cliff",
            duration_s=11.0,
            step_fn=_step_glide_autoland,
            cam_dist=1.90,
            cam_azim_fn=lambda tel, t: float(tel.yaw_deg) + 145.0,
            cam_elev=-15.0,
        )
    )

    # 4. Ground capabilities: bipedal walking, stationary flapping, and catapult jump
    jumped = {"done": False}

    def _step_ground(sim: Stage4CliffSim, f_idx: int, t_s: float, substeps: int):
        if t_s < 2.8:
            sim.set_ground_flap_only(False)
            sim.data.ctrl[0] = 0.78  # brisk RAVEN bipedal walk
            sim.data.ctrl[1] = 0.15 if t_s > 1.4 else 0.0
        elif t_s < 5.5:
            sim.set_ground_flap_only(True)
            sim.data.ctrl[0] = 0.65  # stationary flap in place
            sim.data.ctrl[1] = 0.0
        else:
            sim.set_ground_flap_only(False)
            if not jumped["done"]:
                sim._jump_req = True
                jumped["done"] = True
            sim.data.ctrl[0] = 0.85
            sim.data.ctrl[2] = 0.35
        return sim.step_frame(substeps=substeps, aero_div=4)

    saved.append(
        _record_video(
            "04_ground_walk_stationary_flap_and_jump.mp4",
            world="flat",
            duration_s=8.0,
            step_fn=_step_ground,
            cam_dist=1.60,
            cam_azim_fn=lambda tel, t: float(tel.yaw_deg) + 110.0,
            cam_elev=-12.0,
        )
    )

    # 5. X-Ray cutaway + live aero vectors, wake ribbons & CFD wind streamlines
    def _step_xray_cfd(sim: Stage4CliffSim, f_idx: int, t_s: float, substeps: int):
        if t_s < 1.2:
            sim.data.ctrl[0] = 0.85
            sim.data.ctrl[2] = 0.0
        elif t_s < 4.2:
            sim.set_air_flap_latch(True)
            sim.data.ctrl[0] = 0.78
            sim.data.ctrl[2] = 0.15
        else:
            sim.set_swoop_request(True)
        return sim.step_frame(substeps=substeps, aero_div=4)

    saved.append(
        _record_video(
            "05_xray_and_aero_cfd_overlay.mp4",
            world="cliff",
            duration_s=6.5,
            step_fn=_step_xray_cfd,
            cover_mode="XRAY",
            livery="GOLDEN",
            show_overlay=True,
            show_wind=True,
            cam_dist=1.70,
            cam_azim_fn=lambda tel, t: float(tel.yaw_deg) + 120.0,
            cam_elev=-12.0,
        )
    )

    return saved


def export_mechanism_closeups() -> list[Path]:
    """Render zoomed-in close-up photos of every mechanical subsystem in SKELETON/XRAY modes."""
    mech_dir = SHOWCASE_DIR / "mechanisms"
    mech_dir.mkdir(parents=True, exist_ok=True)
    saved: list[Path] = []

    sim = Stage4CliffSim(world="flat")
    for _ in range(300):
        sim.step(cmd_throttle=0.0, aero_div=4, skip_wingspan=True)
    tel = sim.step(cmd_throttle=0.0, aero_div=4)

    renderer = mujoco.Renderer(sim.model, height=HEIGHT, width=WIDTH)
    try:
        # (filename, cover_mode, lookat_xyz, distance, azimuth, elevation)
        closeups = [
            ("04_wing_zfold_servos_and_pushrods.png", "SKELETON", (-0.040, -0.135, 0.282), 0.36, 132.0, -48.0),
            ("05_raven_leg_servos_horns_springs.png", "SKELETON", (-0.015, -0.055, 0.118), 0.38, 108.0, -8.0),
            ("06_raven_4toe_claws_and_ankle.png", "SKELETON", (-0.015, -0.052, 0.038), 0.22, 52.0, -22.0),
            ("07_active_4dof_tail_actuation.png", "SKELETON", (-0.252, 0.000, 0.284), 0.32, 138.0, -34.0),
            ("08_head_gimbal_beak_and_sensors.png", "XRAY", (0.176, 0.000, 0.294), 0.22, 48.0, -10.0),
        ]
        for fname, mode, look, dist, az, el in closeups:
            apply_eagle_cover_appearance(sim.model, mode, "GOLDEN")
            out_p = mech_dir / fname
            _write_png_rgb(out_p, _render_frame(renderer, sim, tel, np.asarray(look, dtype=float), dist, az, el))
            saved.append(out_p)
            print(f"[mech] {out_p.name}")
    finally:
        renderer.close()

    # Open-wing flight state (wings spread out of the way for unobstructed gearbox/4-bar/battery & wing close-ups)
    sim_air = Stage4CliffSim(world="cliff")
    for _ in range(7500):
        tel_air = sim_air.step(cmd_throttle=0.84, cmd_turn=0.0, cmd_pitch=0.05, aero_div=4, skip_wingspan=True)
    for _ in range(1500):
        tel_air = sim_air.step(cmd_throttle=0.82, cmd_turn=0.0, cmd_pitch=0.05, aero_div=4)
        if tel_air.mode == "AIR_FLAP" and tel_air.wingspan_m > 1.43 and abs(tel_air.roll_deg) < 6.0:
            break

    renderer_air = mujoco.Renderer(sim_air.model, height=HEIGHT, width=WIDTH)
    try:
        apply_eagle_cover_appearance(sim_air.model, "SKELETON", "GOLDEN")
        id_air = sim_air.id_airframe
        id_bat = mujoco.mj_name2id(sim_air.model, mujoco.mjtObj.mjOBJ_BODY, "battery_3s")
        id_mot = mujoco.mj_name2id(sim_air.model, mujoco.mjtObj.mjOBJ_BODY, "motor_r")
        id_con = mujoco.mj_name2id(sim_air.model, mujoco.mjtObj.mjOBJ_BODY, "conrod_r")
        id_fore = mujoco.mj_name2id(sim_air.model, mujoco.mjtObj.mjOBJ_BODY, "wing_forearm_r")

        p_mot = np.asarray(sim_air.data.xpos[id_mot], dtype=float)
        p_con = np.asarray(sim_air.data.xpos[id_con], dtype=float)
        p_bat = np.asarray(sim_air.data.xpos[id_bat], dtype=float)
        p_air = np.asarray(sim_air.data.xpos[id_air], dtype=float)
        wing_p = np.asarray(sim_air.data.xpos[id_fore], dtype=float)
        yaw = float(tel_air.yaw_deg)

        air_closeups = [
            ("01_motors_and_24_to_1_gears.png", np.array([p_mot[0], p_air[1], p_mot[2] - 0.01]), 0.22, yaw + 55.0, -10.0),
            ("02_grashof_4bar_linkage.png", np.array([p_con[0], p_con[1] - 0.02, p_con[2] + 0.02]), 0.24, yaw + 26.0, -14.0),
            ("03_sliding_3s_lipo_and_xt60.png", np.array([p_bat[0], p_bat[1], p_bat[2]]), 0.24, yaw + 110.0, -10.0),
            ("09_spread_wing_feathers_and_tendons.png", np.array([wing_p[0], wing_p[1] - 0.12, wing_p[2]]), 0.72, yaw + 125.0, -52.0),
        ]
        for fname, look, dist, az, el in air_closeups:
            out_p = mech_dir / fname
            _write_png_rgb(out_p, _render_frame(renderer_air, sim_air, tel_air, look, dist, az, el))
            saved.append(out_p)
            print(f"[mech] {out_p.name}")
    finally:
        renderer_air.close()

    return saved


def main() -> None:
    t0 = time.perf_counter()
    print("=== Exporting Multi-Angle 3D Model Photos ===")
    photos = export_model_photos()
    print("=== Exporting Mechanism Close-Up Photos ===")
    mechs = export_mechanism_closeups()
    print("=== Exporting Simulation Videos ===")
    videos = export_simulation_videos()
    dt = time.perf_counter() - t0
    print(f"=== Done in {dt:.1f}s: {len(photos)} photos, {len(mechs)} mechanism close-ups, {len(videos)} videos ===")


if __name__ == "__main__":
    main()
