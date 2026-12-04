r"""
Stage 4 Interactive Alpine Cliff-to-Valley Viewer: Side-by-Side 3D + 6-Chart Live Scope.

Launch via:
  .\aquila_sim_v2\launch_stage4_cliff_flight.ps1
  (or aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.viewers.run_stage4_cliff_flight)

Controls:
  - [K]              : Toggle Flap In Place on land (flap wings cleanly without walking)
  - [U]              : Wing-Thrust Takeoff from land (flaps wings, builds thrust, lifts off & climbs; no launch!)
  - [M]              : Toggle Run + Flap mode (`GROUND_WING`: spread wings & sprint)
  - [Hold Up / Down] : Ground WALK: walk / stop | GROUND_FLAP / GROUND_WING / AIR: ramp & hold Thrust 0<->100%
  - [Hold L / R]     : Ground Steer Left & Right | In Air: Coordinated Bank + Functional Tail Turn
  - [Enter]          : Ground Jump Leap (`CATAPULT`) | In Air: Toggle Flap Cruise <-> Motor-Off Soar Glide
  - [Hold 8 / 9]     : (Top-row OR Numpad 8 / 9) Pitch UP Climb / Steep Nose Dive (-45..-75 deg + auto recovery)
  - [D] / [F] / [L]  : Toggle M-Swoop Dive | Toggle Flare | Toggle Auto-Land (Best Safe Spot)
  - [X] / [Y]        : Cycle Outer Eagle Cover (Covered -> X-Ray -> Skeleton) | Toggle Livery (Golden / White-Head)
  - [T] / [G] / [V]  : Toggle 3.5 m/s Wind | Dryden Gusts | 3D Force Vectors & Wake
  - [Space] / [C]    : Pause / Resume | Cycle Camera (CHASE / SIDE / TOP / FPV)
  - [B] / [R] / [End]: Open & Tile Live Telemetry Scope | Reset upright onto Start Point
"""
from __future__ import annotations

import argparse
from collections import deque
import ctypes
import ctypes.wintypes
import sys
import time

import mujoco
import mujoco.viewer
import numpy as np

from .aero_overlay import (
    COVER_MODES,
    LIVERIES,
    append_aero_scene_vectors,
    apply_eagle_cover_appearance,
    compute_foot_ground_reaction_n,
    compute_wingtip_world_positions,
)
from .live_scope import LiveTelemetryScope
from ..physics.stage4_cliff_sim import Stage4CliffSim

_IS_WIN = sys.platform.startswith("win")
VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN = 0x25, 0x26, 0x27, 0x28
VK_6, VK_7, VK_8, VK_9 = 0x36, 0x37, 0x38, 0x39
VK_NUMPAD8, VK_NUMPAD9 = 0x68, 0x69

CAM_MODES = [
    ("DYNAMIC CHASE (FOLLOW)", 1.60, -14.0),
    ("SIDE WING/TAIL PROFILE", 1.05, -8.0),
    ("TOP PLANFORM OVERVIEW", 1.75, -72.0),
    ("EAGLE EYE POV", 0.05, -6.0),
]


def _mujoco_active() -> bool:
    if not _IS_WIN:
        return False
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return False
        buf = ctypes.create_unicode_buffer(128)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, 128)
        return "MuJoCo" in buf.value
    except Exception:
        return False


def _vk_down(vk: int) -> bool:
    if not _IS_WIN:
        return False
    try:
        return bool(ctypes.windll.user32.GetAsyncKeyState(vk) & 0x8000)
    except Exception:
        return False


def _tile_split_windows() -> bool:
    """Dock MuJoCo 3D viewer on Left 55% and Live Scope app window on Right 45%."""
    if not _IS_WIN:
        return False
    try:
        user32 = ctypes.windll.user32
        wa = ctypes.wintypes.RECT()
        if not user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(wa), 0):  # SPI_GETWORKAREA
            return False
        x0, y0 = int(wa.left), int(wa.top)
        w_tot = max(800, int(wa.right - wa.left))
        h_tot = max(500, int(wa.bottom - wa.top))
        w_left = int(round(0.55 * w_tot))
        w_right = w_tot - w_left

        found: dict[str, int] = {}
        enum_cb_type = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)

        def _enum_cb(hwnd: int, _lp: int) -> bool:
            if not user32.IsWindowVisible(hwnd):
                return True
            ln = user32.GetWindowTextLengthW(hwnd)
            if ln <= 0:
                return True
            buf = ctypes.create_unicode_buffer(ln + 1)
            user32.GetWindowTextW(hwnd, buf, ln + 1)
            title = buf.value
            if "MuJoCo" in title and "mj" not in found:
                found["mj"] = hwnd
            elif "Aquila Orni-2 Live Telemetry" in title and "scope" not in found:
                found["scope"] = hwnd
            return True

        user32.EnumWindows(enum_cb_type(_enum_cb), 0)
        if "mj" in found:
            user32.ShowWindow(found["mj"], 9)  # SW_RESTORE
            user32.MoveWindow(found["mj"], x0, y0, w_left, h_tot, True)
        if "scope" in found:
            user32.ShowWindow(found["scope"], 9)
            user32.MoveWindow(found["scope"], x0 + w_left, y0, w_right, h_tot, True)
        return ("mj" in found) and ("scope" in found)
    except Exception:
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage 4 Alpine Cliff / Flat Land Viewer (1.0x Real-Time + Split Live Scope)")
    parser.add_argument("--open-plots", action="store_true", help="Open live streaming telemetry graphs on launch (default ON)")
    parser.add_argument("--no-plots", action="store_true", help="Disable auto-launching the Live Scope browser window")
    parser.add_argument("--flat", action="store_true", help="Launch into pure Flat Straight Land (zero trees/mountains) instead of Alpine Cliff")
    parser.add_argument("--gimbal", action="store_true", help="Launch exposed-skeleton eagle on a Center Gimbal Lab Stand (no outdoor environment)")
    args = parser.parse_args()
    auto_open = not args.no_plots

    scope = LiveTelemetryScope()
    scope_url = scope.start()
    if auto_open or args.open_plots:
        scope.open_browser(prefer_app=True)

    cur_world: str | None = "gimbal" if args.gimbal else ("flat" if args.flat else "cliff")
    appearance = {"cover_idx": 2 if cur_world == "gimbal" else 0, "livery_idx": 0}
    print("[Stage 4 Simulator] Split-Screen Mode — Spawn Cliff + Plain Land default (use -Flat or UI button for Flat Land)")
    print(f"  Live Telemetry Scope: {scope_url}  ([B] to re-open / tile side-by-side)")
    print("  [K] Flap In Place | [U] Wing Takeoff | [M] Run+Flap | [X] Cover/X-Ray | [Y] Livery | [L] Auto-Land | [R] Reset")

    try:
        while cur_world is not None:
            sim = Stage4CliffSim(world=cur_world)
            apply_eagle_cover_appearance(
                sim.model,
                COVER_MODES[appearance["cover_idx"]],
                LIVERIES[appearance["livery_idx"]],
            )
            switch_to: str | None = None
            ui = {
                "cam": 0,
                "wind_on": (cur_world == "gimbal"),
                "wind_vis": True,
                "gust_on": False,
                "vecs_on": True,
                "rays_on": False,
                "flare": False,
                "paused": False,
                "step_once": False,
                "ui_pitch": 0.0,
                "last_yaw": 0.0,
                "cam_init": False,
                "kb_thr": False,
                "tiled": False,
                "restore_vis_ticks": 0,
            }
            _LOCKED_VIS_KEYS = frozenset(
                ord(ch) for s in "umfcdtvwxybklr" for ch in (s, s.upper())
            )
            wake_ring: deque[tuple[np.ndarray, np.ndarray]] = deque(maxlen=26)
            wake_step_ctr = 0

            def _reset_to_flat_runway() -> None:
                ui["flare"] = False
                ui["ui_pitch"] = 0.0
                wake_ring.clear()
                sim.cancel_autoland()
                sim.cancel_wing_takeoff()
                sim.reset()
                if sim._world_mode == "cliff":
                    sim.data.qpos[0] = 25.0
                    sim.data.qpos[2] -= 36.0
                    mujoco.mj_forward(sim.model, sim.data)
                sim.set_ground_wing_mode(True)
                sim.data.ctrl[0] = 0.45
                sim.data.ctrl[2] = 0.0
                sim.data.ctrl[3] = 3.5 if ui["wind_on"] else 0.0
                sim.env.turbulence_intensity = 0.35 if ui["gust_on"] else 0.0
                ui["cam_init"] = True

            viewer_ref: list[mujoco.viewer.Handle | None] = [None]

            def key_cb(keycode: int) -> None:
                if keycode in _LOCKED_VIS_KEYS:
                    ui["restore_vis_ticks"] = 3
                if keycode in (257, 335):  # Enter -> Jump / In-Air Toggle Flap <-> Soar
                    sim.cancel_autoland()
                    sim.cancel_wing_takeoff()
                    if sim._phase in ("STAND", "WALK", "GROUND_WING", "GROUND_FLAP"):
                        sim.trigger_jump()
                        sim.data.ctrl[0] = max(float(sim.data.ctrl[0]), 0.85)
                    else:
                        new_flap = not sim._air_flap_latch
                        sim.set_air_flap_latch(new_flap)
                        sim.data.ctrl[0] = max(float(sim.data.ctrl[0]), 0.80) if new_flap else 0.0
                elif keycode in (ord("k"), ord("K")):
                    sim.cancel_autoland()
                    sim.cancel_wing_takeoff()
                    gf_next = not sim._ground_flap_only
                    sim.set_ground_flap_only(gf_next)
                    if gf_next and sim.data.ctrl[0] < 0.25:
                        sim.data.ctrl[0] = 0.55
                elif keycode in (ord("u"), ord("U")):
                    if sim._ground_takeoff_active:
                        sim.cancel_wing_takeoff()
                    else:
                        ui["ui_pitch"] = 0.0
                        sim.start_wing_takeoff()
                elif keycode in (ord("m"), ord("M")):
                    sim.cancel_autoland()
                    sim.cancel_wing_takeoff()
                    gw_next = not sim._ground_wing_mode
                    sim.set_ground_wing_mode(gw_next)
                    if gw_next and sim.data.ctrl[0] < 0.25:
                        sim.data.ctrl[0] = 0.35
                elif keycode in (ord("d"), ord("D")):
                    sim.cancel_autoland()
                    sim.cancel_wing_takeoff()
                    sim.set_swoop_request(not sim._swoop_req)
                elif keycode in (ord("l"), ord("L")):
                    sim.cancel_wing_takeoff()
                    if sim._al_active:
                        sim.cancel_autoland()
                        ui["flare"] = False
                    else:
                        ui["ui_pitch"] = 0.0
                        sim.start_autoland(None)
                elif keycode == 32:  # Space -> Pause / Resume
                    ui["paused"] = not ui["paused"]
                elif keycode in (ord("t"), ord("T")):
                    ui["wind_on"] = not ui["wind_on"]
                    sim.data.ctrl[3] = (5.5 if cur_world == "gimbal" else 3.5) if ui["wind_on"] else 0.0
                elif keycode in (ord("g"), ord("G")):
                    ui["gust_on"] = not ui["gust_on"]
                    sim.env.turbulence_intensity = 0.35 if ui["gust_on"] else 0.0
                elif keycode in (ord("v"), ord("V")):
                    ui["vecs_on"] = not ui["vecs_on"]
                elif keycode in (ord("w"), ord("W")):
                    ui["wind_vis"] = not ui["wind_vis"]
                elif keycode in (ord("x"), ord("X")):
                    appearance["cover_idx"] = (appearance["cover_idx"] + 1) % len(COVER_MODES)
                    apply_eagle_cover_appearance(
                        sim.model,
                        COVER_MODES[appearance["cover_idx"]],
                        LIVERIES[appearance["livery_idx"]],
                    )
                elif keycode in (ord("y"), ord("Y")):
                    appearance["livery_idx"] = (appearance["livery_idx"] + 1) % len(LIVERIES)
                    apply_eagle_cover_appearance(
                        sim.model,
                        COVER_MODES[appearance["cover_idx"]],
                        LIVERIES[appearance["livery_idx"]],
                    )
                elif keycode in (ord("b"), ord("B")):
                    scope.open_browser(prefer_app=True)
                    ui["tiled"] = False
                elif keycode in (ord("c"), ord("C")):
                    ui["cam"] = (ui["cam"] + 1) % len(CAM_MODES)
                    ui["cam_init"] = True
                elif keycode in (ord("f"), ord("F")):
                    sim.cancel_autoland()
                    sim.cancel_wing_takeoff()
                    ui["flare"] = not ui["flare"]
                    sim.set_perch_request(ui["flare"])
                elif keycode == ord("0"):
                    sim.set_manual_fold(None)
                elif keycode in (269, ord("r"), ord("R")):  # End / R -> Reset
                    ui["flare"] = False
                    ui["ui_pitch"] = 0.0
                    wake_ring.clear()
                    sim.cancel_autoland()
                    sim.cancel_wing_takeoff()
                    sim.reset()
                    sim.data.ctrl[2] = 0.0
                    sim.data.ctrl[3] = (5.5 if cur_world == "gimbal" else 3.5) if ui["wind_on"] else 0.0
                    sim.env.turbulence_intensity = 0.35 if ui["gust_on"] else 0.0
                    ui["cam_init"] = True

            def _apply_scope_commands() -> None:
                nonlocal switch_to
                for msg in scope.pop_commands():
                    cmd = str(msg.get("cmd", ""))
                    val = msg.get("value", None)
                    if cmd == "toggle_world":
                        switch_to = "flat" if cur_world == "cliff" else "cliff"
                        if viewer_ref[0] is not None:
                            viewer_ref[0].close()
                        return
                    elif cmd == "set_world" and val in ("flat", "cliff", "gimbal"):
                        if str(val) != cur_world:
                            switch_to = str(val)
                            if viewer_ref[0] is not None:
                                viewer_ref[0].close()
                            return
                    elif cmd == "autoland_best":
                        ui["ui_pitch"] = 0.0
                        sim.start_autoland(None)
                    elif cmd == "autoland_target" and isinstance(val, dict):
                        ui["ui_pitch"] = 0.0
                        sim.start_autoland((float(val.get("x", 0.0)), float(val.get("y", 0.0))))
                    elif cmd == "autoland_cancel":
                        sim.cancel_autoland()
                        ui["flare"] = False
                    elif cmd == "wing_takeoff":
                        if sim._ground_takeoff_active:
                            sim.cancel_wing_takeoff()
                        else:
                            ui["ui_pitch"] = 0.0
                            sim.start_wing_takeoff()
                    elif cmd == "wing_takeoff_cancel":
                        sim.cancel_wing_takeoff()
                    elif cmd == "toggle_ground_flap":
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        gf_next = not sim._ground_flap_only
                        sim.set_ground_flap_only(gf_next)
                        if gf_next and sim.data.ctrl[0] < 0.25:
                            sim.data.ctrl[0] = 0.55
                    elif cmd == "toggle_ground_wing":
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        gw_next = not sim._ground_wing_mode
                        sim.set_ground_wing_mode(gw_next)
                        if gw_next and sim.data.ctrl[0] < 0.25:
                            sim.data.ctrl[0] = 0.35
                    elif cmd == "toggle_pause":
                        ui["paused"] = not ui["paused"]
                    elif cmd == "single_step":
                        ui["paused"] = True
                        ui["step_once"] = True
                    elif cmd == "set_slowmo" and val is not None:
                        sim.data.ctrl[4] = max(0.05, min(1.0, float(val)))
                    elif cmd == "set_throttle" and val is not None:
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        v = max(0.0, min(1.0, float(val)))
                        sim.data.ctrl[0] = v
                        if sim._phase == "AIR_FLIGHT":
                            sim.set_air_flap_latch(v >= 0.12)
                    elif cmd == "ramp_throttle" and val is not None:
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        v = max(0.0, min(1.0, float(sim.data.ctrl[0]) + float(val)))
                        sim.data.ctrl[0] = v
                        if sim._phase == "AIR_FLIGHT":
                            sim.set_air_flap_latch(v >= 0.12)
                    elif cmd == "set_pitch" and val is not None:
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        ui["ui_pitch"] = max(-1.0, min(1.0, float(val)))
                        sim.data.ctrl[2] = ui["ui_pitch"]
                        if ui["ui_pitch"] > -0.2:
                            sim.set_swoop_request(False)
                    elif cmd == "toggle_swoop":
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        sim.set_swoop_request(not sim._swoop_req)
                    elif cmd == "toggle_soar":
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        sim.set_swoop_request(False)
                        sim.set_air_flap_latch(False)
                        sim.data.ctrl[0] = 0.0
                    elif cmd == "toggle_flare":
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        ui["flare"] = not ui["flare"]
                        sim.set_perch_request(ui["flare"])
                    elif cmd == "jump":
                        sim.cancel_autoland()
                        sim.cancel_wing_takeoff()
                        sim.trigger_jump()
                        sim.data.ctrl[0] = max(float(sim.data.ctrl[0]), 0.85)
                    elif cmd == "toggle_wind":
                        ui["wind_on"] = not ui["wind_on"]
                        sim.data.ctrl[3] = 3.5 if ui["wind_on"] else 0.0
                    elif cmd == "set_wind" and val is not None:
                        w = max(0.0, min(8.0, float(val)))
                        sim.data.ctrl[3] = w
                        ui["wind_on"] = w > 0.05
                    elif cmd == "toggle_lidar_rays":
                        ui["rays_on"] = not ui["rays_on"]
                        ui["restore_vis_ticks"] = 2
                    elif cmd == "toggle_gust":
                        ui["gust_on"] = not ui["gust_on"]
                        sim.env.turbulence_intensity = 0.35 if ui["gust_on"] else 0.0
                    elif cmd == "toggle_vectors":
                        ui["vecs_on"] = not ui["vecs_on"]
                    elif cmd == "toggle_wind_vis":
                        ui["wind_vis"] = not ui["wind_vis"]
                    elif cmd == "toggle_cover_mode":
                        appearance["cover_idx"] = (appearance["cover_idx"] + 1) % len(COVER_MODES)
                        apply_eagle_cover_appearance(
                            sim.model,
                            COVER_MODES[appearance["cover_idx"]],
                            LIVERIES[appearance["livery_idx"]],
                        )
                    elif cmd == "toggle_livery":
                        appearance["livery_idx"] = (appearance["livery_idx"] + 1) % len(LIVERIES)
                        apply_eagle_cover_appearance(
                            sim.model,
                            COVER_MODES[appearance["cover_idx"]],
                            LIVERIES[appearance["livery_idx"]],
                        )
                    elif cmd == "cycle_cam":
                        ui["cam"] = (ui["cam"] + 1) % len(CAM_MODES)
                        ui["cam_init"] = True
                    elif cmd == "preset_flat_takeoff":
                        _reset_to_flat_runway()
                    elif cmd == "reset":
                        key_cb(ord("r"))

            step_blk = sim.dt * 8
            with mujoco.viewer.launch_passive(
                sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=False
            ) as viewer:
                viewer_ref[0] = viewer
                base_vis_flags = np.array(viewer.opt.flags, dtype=np.uint8).copy()
                base_vis_flags[mujoco.mjtVisFlag.mjVIS_RANGEFINDER] = 0
                with viewer.lock():
                    viewer.opt.flags[:] = base_vis_flags
                viewer.cam.lookat[:] = [0.0, 0.0, 0.85] if cur_world == "gimbal" else ([0.15, 0.0, 0.25] if cur_world == "flat" else [2.60, 0.0, 36.22])
                viewer.cam.distance = CAM_MODES[0][1]
                viewer.cam.azimuth = 158.0
                viewer.cam.elevation = CAM_MODES[0][2]

                t_launch = time.perf_counter()
                last_tile_try = 0.0
                last_wall = t_launch
                last_pub = 0.0
                accum = 0.0
                tel = sim.step_frame(substeps=8, aero_div=4)
                ui["last_yaw"] = tel.yaw_deg

                while viewer.is_running() and switch_to is None:
                    now = time.perf_counter()
                    dt_wall = min(0.04, now - last_wall)
                    last_wall = now

                    if (auto_open or args.open_plots) and not ui["tiled"] and (now - t_launch < 5.0) and (now - last_tile_try >= 0.35):
                        last_tile_try = now
                        ui["tiled"] = _tile_split_windows()

                    _apply_scope_commands()
                    if switch_to is not None:
                        break

                    if not ui["paused"]:
                        slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[4])))
                        accum += dt_wall * slow_scale

                    if _mujoco_active():
                        up_dn, dn_dn = _vk_down(VK_UP), _vk_down(VK_DOWN)
                        lft_dn, rgt_dn = _vk_down(VK_LEFT), _vk_down(VK_RIGHT)
                        p8_dn = _vk_down(VK_8) or _vk_down(VK_NUMPAD8)
                        p9_dn = _vk_down(VK_9) or _vk_down(VK_NUMPAD9)
                        f6_dn, f7_dn = _vk_down(VK_6), _vk_down(VK_7)
                        if up_dn or dn_dn or lft_dn or rgt_dn or p8_dn or p9_dn or f6_dn or f7_dn:
                            sim.cancel_autoland()
                            if up_dn or dn_dn or p8_dn or p9_dn or f6_dn or f7_dn:
                                sim.cancel_wing_takeoff()
                        if (not sim._al_active) and (not sim._ground_takeoff_active):
                            if sim._phase in ("STAND", "WALK") and (not sim._ground_wing_mode) and (not sim._ground_flap_only):
                                if up_dn:
                                    ui["kb_thr"] = True
                                    sim.data.ctrl[0] = 0.78
                                elif dn_dn:
                                    ui["kb_thr"] = True
                                    sim.data.ctrl[0] = 0.0
                                elif ui["kb_thr"]:
                                    sim.data.ctrl[0] = 0.0
                                    ui["kb_thr"] = False
                            else:
                                if up_dn:
                                    sim.data.ctrl[0] = min(1.0, float(sim.data.ctrl[0]) + 0.55 * dt_wall)
                                    if sim._phase == "AIR_FLIGHT":
                                        sim.set_air_flap_latch(True)
                                elif dn_dn:
                                    sim.data.ctrl[0] = max(0.0, float(sim.data.ctrl[0]) - 0.65 * dt_wall)
                                    if sim._phase == "AIR_FLIGHT" and sim.data.ctrl[0] < 0.05:
                                        sim.set_air_flap_latch(False)

                            if lft_dn:
                                sim.data.ctrl[1] = -0.85
                            elif rgt_dn:
                                sim.data.ctrl[1] = +0.85
                            else:
                                sim.data.ctrl[1] = 0.0

                            if p8_dn:
                                sim.data.ctrl[2] = +0.85
                                ui["ui_pitch"] = 0.0
                                sim.set_swoop_request(False)
                            elif p9_dn:
                                sim.data.ctrl[2] = -0.90
                                ui["ui_pitch"] = 0.0
                            else:
                                sim.data.ctrl[2] = ui["ui_pitch"]

                            if f6_dn or f7_dn:
                                cur = 0.01 * tel.fold_pct if sim._manual_fold_override is None else sim._manual_fold_override
                                step_f = -0.9 * dt_wall if f6_dn else +0.9 * dt_wall
                                sim.set_manual_fold(cur + step_f)

                    with viewer.lock():
                        if ui["restore_vis_ticks"] > 0:
                            viewer.opt.flags[:] = base_vis_flags
                            viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_RANGEFINDER] = 1 if ui["rays_on"] else 0
                            ui["restore_vis_ticks"] -= 1
                        if ui["step_once"]:
                            tel = sim.step_frame(substeps=8, aero_div=4)
                            ui["step_once"] = False
                        elif not ui["paused"]:
                            blk_cnt = 0
                            while accum >= step_blk and blk_cnt < 6:
                                tel = sim.step_frame(substeps=8, aero_div=4)
                                accum -= step_blk
                                blk_cnt += 1
                                wake_step_ctr += 1
                                if ui["vecs_on"] and (wake_step_ctr % 2 == 0) and tel.mode.startswith("AIR"):
                                    wake_ring.append(compute_wingtip_world_positions(sim))
                            if blk_cnt >= 6:
                                accum = 0.0

                        append_aero_scene_vectors(
                            viewer.user_scn,
                            sim,
                            tel,
                            show_vectors=ui["vecs_on"],
                            show_wind=ui["wind_vis"],
                            show_lidar_pts=ui["rays_on"],
                            base_ngeom=0,
                            wake_history=wake_ring if tel.mode.startswith("AIR") else None,
                        )

                        cm = ui["cam"]
                        if cm == 3:
                            eye_id = mujoco.mj_name2id(sim.model, mujoco.mjtObj.mjOBJ_CAMERA, "eagle_eye_cam")
                            if eye_id >= 0:
                                viewer.cam.type = mujoco.mjtCamera.mjCAMERA_FIXED
                                viewer.cam.fixedcamid = int(eye_id)
                            else:
                                fpv = sim.data.site_xpos[sim.site_fpv]
                                fwd = sim.data.xmat[sim.id_airframe].reshape(3, 3)[:, 0]
                                viewer.cam.type = mujoco.mjtCamera.mjCAMERA_FREE
                                viewer.cam.lookat[:] = fpv + 2.0 * fwd
                                viewer.cam.distance = 0.06
                                viewer.cam.azimuth = tel.yaw_deg + 180.0
                                viewer.cam.elevation = -4.0 + tel.pitch_deg
                        else:
                            viewer.cam.type = mujoco.mjtCamera.mjCAMERA_FREE
                            target = [
                                float(tel.pos_world[0]),
                                float(tel.pos_world[1]),
                                max(float(tel.pos_world[2]) - 0.04, 0.25),
                            ]
                            for k in range(3):
                                viewer.cam.lookat[k] += 0.22 * (target[k] - viewer.cam.lookat[k])
                            if ui["cam_init"]:
                                viewer.cam.distance = CAM_MODES[cm][1]
                                viewer.cam.elevation = CAM_MODES[cm][2]
                                viewer.cam.azimuth = tel.yaw_deg + (162.0 if cm == 0 else (92.0 if cm == 1 else 180.0))
                                ui["cam_init"] = False
                            elif cm == 0:
                                dyaw = (tel.yaw_deg - ui["last_yaw"] + 180.0) % 360.0 - 180.0
                                if abs(dyaw) > 0.01:
                                    viewer.cam.azimuth += 0.85 * dyaw
                        ui["last_yaw"] = tel.yaw_deg

                    if now - last_pub >= 0.033:
                        grf = compute_foot_ground_reaction_n(sim.model, sim.data, foot_only=False)
                        scope.publish({
                            "t": round(float(sim.data.time), 3),
                            "world": tel.world_mode,
                            "mode": tel.mode,
                            "ias": round(tel.airspeed_mps, 3),
                            "vz": round(float(tel.vel_world[2]), 3),
                            "alt": round(tel.altitude_asl_m, 3),
                            "agl": round(tel.altitude_agl_m, 3),
                            "gnd_spd": round(tel.ground_speed_mps, 3),
                            "x": round(float(tel.pos_world[0]), 2),
                            "y": round(float(tel.pos_world[1]), 2),
                            "z": round(float(tel.pos_world[2]), 2),
                            "yaw": round(tel.yaw_deg, 1),
                            "tail_r": round(tel.tail_roll_deg, 1),
                            "tail_p": round(tel.tail_pitch_deg, 1),
                            "tail_y": round(tel.tail_yaw_deg, 1),
                            "tail_s": round(tel.tail_spread_pct, 0),
                            "span": round(tel.wingspan_m, 2),
                            "fold": round(tel.fold_pct, 0),
                            "cam": CAM_MODES[ui["cam"]][0],
                            "lift": round(tel.lift_n, 3),
                            "thrust": round(tel.thrust_n, 3),
                            "net_fx": round(tel.net_thrust_n, 3),
                            "drag": round(tel.drag_n, 3),
                            "pitch": round(tel.pitch_deg, 2),
                            "roll": round(tel.roll_deg, 2),
                            "hz": round(tel.flap_hz, 2),
                            "pwr": round(tel.motor_l_w + tel.motor_r_w, 2),
                            "grf_z": round(float(grf[2]), 2),
                            "pin": round(tel.pin_err_mm, 3),
                            "thr": round(float(sim.data.ctrl[0]), 3),
                            "wind": round(float(sim.data.ctrl[3]), 2),
                            "g_wing": bool(sim._ground_wing_mode),
                            "g_flap": bool(sim._ground_flap_only),
                            "to_active": bool(tel.takeoff_active),
                            "to_stage": tel.takeoff_stage,
                            "paused": bool(ui["paused"]),
                            "gust": bool(ui["gust_on"]),
                            "cover": COVER_MODES[appearance["cover_idx"]],
                            "livery": LIVERIES[appearance["livery_idx"]],
                            "lidar_agl": round(tel.lidar_agl_m, 2),
                            "cliff_drop": round(tel.cliff_drop_m, 2),
                            "lidar_fan": [
                                round(float(sim.sensors.frame.lidar_ranges.get(k, -1.0)), 1)
                                for k in ("lidar_fwd_near", "lidar_fwd_mid", "lidar_fwd_far", "lidar_fwd_left", "lidar_fwd_right")
                            ],
                            "depth_grid": sim.sensors.frame.depth_grid,
                            "depth_pts": sim.sensors.frame.depth_pts_rel,
                            "pitot": round(tel.pitot_airspeed_mps, 2),
                            "mag_yaw": round(tel.yaw_mag_deg, 1),
                            "baro": round(float(sim.sensors.frame.baro_alt_m), 2),
                            "gnss": [round(float(v), 1) for v in tel.gnss_pos_m],
                            "touch_n": [round(float(tel.touch_l_n), 1), round(float(tel.touch_r_n), 1)],
                            "wind_on": bool(ui["wind_on"]),
                            "wind_vis": bool(ui["wind_vis"]),
                            "vecs_on": bool(ui["vecs_on"]),
                            "rays_on": bool(ui["rays_on"]),
                            "slowmo": round(float(sim.data.ctrl[4]), 2),
                            "al_active": bool(tel.autoland_active),
                            "al_stage": tel.autoland_stage,
                            "al_tx": round(tel.autoland_target_x, 1),
                            "al_ty": round(tel.autoland_target_y, 1),
                            "al_dist": round(tel.autoland_dist_m, 1),
                        })
                        last_pub = now

                    # Minimal 5-line 3D Sim HUD (essentials only; full details live beside graphs in Live Scope)
                    if ui["paused"]:
                        status_tag = "PAUSED"
                    elif tel.autoland_active:
                        status_tag = f"AUTO-LAND: {tel.autoland_stage} ({tel.autoland_dist_m:.0f} m)"
                    elif tel.takeoff_active:
                        status_tag = f"TAKEOFF: {tel.takeoff_stage}"
                    elif tel.autoland_stage == "LANDED":
                        status_tag = "LANDED"
                    else:
                        status_tag = "LIVE"
                    if appearance["cover_idx"] != 0:
                        status_tag = f"{status_tag} [{COVER_MODES[appearance['cover_idx']]}]"
                    if ui["wind_on"] or float(sim.data.ctrl[3]) > 0.1:
                        status_tag = f"{status_tag} | WIND {float(sim.data.ctrl[3]):.1f}"
                    left_lbl = (
                        "Mode / Status\n"
                        "Pos (X, Y, Z) / AGL\n"
                        "Speed (Air / Gnd / Vz)\n"
                        "Thrust / Throttle / Flap\n"
                        "Attitude (Pitch / Roll)"
                    )
                    right_val = (
                        f"{tel.mode}  |  {status_tag}\n"
                        f"({tel.pos_world[0]:+6.1f}, {tel.pos_world[1]:+5.1f}, {tel.altitude_asl_m:5.1f}) m  |  AGL {tel.altitude_agl_m:4.1f} m\n"
                        f"{tel.airspeed_mps:4.1f} / {tel.ground_speed_mps:4.1f} m/s  |  Vz {float(tel.vel_world[2]):+4.1f} m/s\n"
                        f"{tel.thrust_n:+5.1f} N ({100.0 * float(sim.data.ctrl[0]):3.0f}%)  |  {tel.flap_hz:4.2f} Hz\n"
                        f"{tel.pitch_deg:+5.1f} deg  |  {tel.roll_deg:+5.1f} deg"
                    )
                    viewer.set_texts([(
                        mujoco.mjtFontScale.mjFONTSCALE_150,
                        mujoco.mjtGridPos.mjGRID_TOPLEFT,
                        left_lbl,
                        right_val,
                    )])
                    viewer.sync()
                    time.sleep(0.001)

            cur_world = switch_to
    finally:
        scope.stop()


if __name__ == "__main__":
    main()
