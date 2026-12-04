r"""
Stage 1 Interactive Viewer: Multi-Piece Foldable Feathered Wings on Bench.
Launch via:
  aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.viewers.run_stage1_wing_bench

Controls (conflict-free with MuJoCo built-ins):
  - [Enter]      : Cycle wing posture: OPEN FLIGHT (1.50 m) -> M-SWOOP (48%) -> COMPACT FOLD (0.39 m)
  - [6] / [7]    : Hold/Tap to Unfold <-> Fold Wings continuously (or drag Wing_Fold slider)
  - [Up] / [Down]: Flap Throttle +-5% (starts 0% still so you can inspect gears/servos/feathers!)
  - [C]          : Switch camera angle (Overview -> Shoulder Fold Servo -> Wrist Feather Fan -> Top Planform)
  - [8] / [9]    : Adjust Alula slot deploy | [End] Calm Stop & Open
  - You can ALWAYS freely drag with Mouse (Left=orbit, Right=pan, Scroll=zoom) & use Right sliders!
"""
from __future__ import annotations

import ctypes
import sys
import time

import mujoco
import mujoco.viewer

from ..cad.build_stage1_wing_bench import SH_SWEEP_MAX_RAD
from ..physics.stage1_wing_bench_sim import Stage1WingBenchSim

_IS_WIN = sys.platform.startswith("win")
VK_6, VK_7 = 0x36, 0x37

CAM_PRESETS = [
    ("OVERVIEW", [0.00, 0.00, 0.50], 1.42, 138.0, -24.0),
    ("SHOULDER FOLD SERVO & PUSHRODS", [0.01, 0.14, 0.54], 0.42, 132.0, -30.0),
    ("WRIST & P6-P10 FEATHER FAN", [-0.04, 0.42, 0.56], 0.56, 128.0, -48.0),
    ("TOP PLANFORM (1.50m <-> 0.39m)", [-0.06, 0.00, 0.52], 1.65, 90.0, -86.0),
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


def _apply_cam(cam: mujoco.MjvCamera, preset_idx: int) -> None:
    _, lookat, dist, azim, elev = CAM_PRESETS[preset_idx % len(CAM_PRESETS)]
    cam.lookat[:] = lookat
    cam.distance = dist
    cam.azimuth = azim
    cam.elevation = elev


def main() -> None:
    sim = Stage1WingBenchSim()
    fold_presets = [
        (0.00, 0.00, "OPEN FLIGHT (1.50 m)"),
        (0.48, 0.00, "M-SWOOP GLIDE (1.12 m)"),
        (1.00, 0.00, "COMPACT Z-FOLD (~0.39 m)"),
    ]
    state = {"fold_idx": 0, "cam_idx": 0, "last_slider_cam": 0}

    def key_cb(keycode: int) -> None:
        if keycode in (257, 335):  # Enter -> cycle Open / M-Swoop / Compact Z-Fold
            state["fold_idx"] = (state["fold_idx"] + 1) % len(fold_presets)
            fr, alu, _ = fold_presets[state["fold_idx"]]
            sim.data.ctrl[3] = fr * SH_SWEEP_MAX_RAD
            sim.data.ctrl[6] = alu
        elif keycode in (ord("c"), ord("C")):
            state["cam_idx"] = (state["cam_idx"] + 1) % len(CAM_PRESETS)
            sim.data.ctrl[2] = float(state["cam_idx"])
            state["last_slider_cam"] = state["cam_idx"]
        elif keycode == 265:  # Up Arrow -> +5% Flap Throttle
            sim.data.ctrl[0] = min(1.0, round(float(sim.data.ctrl[0]) + 0.05, 2))
        elif keycode == 264:  # Down Arrow -> -5% Flap Throttle
            sim.data.ctrl[0] = max(0.0, round(float(sim.data.ctrl[0]) - 0.05, 2))
        elif keycode == ord("8"):
            sim.data.ctrl[6] = min(0.44, round(float(sim.data.ctrl[6]) + 0.11, 2))
        elif keycode == ord("9"):
            sim.data.ctrl[6] = max(0.0, round(float(sim.data.ctrl[6]) - 0.11, 2))
        elif keycode == 269:  # End -> Calm Stop, Re-level & Unfold Open
            state["fold_idx"] = 0
            sim.reset()
            sim.data.ctrl[2] = float(state["cam_idx"])

    print("[Stage 1 Wing Bench] Ready!")
    print("  [Enter] Cycle Open Flight (1.50 m) -> M-Swoop -> Compact Z-Fold (0.39 m)")
    print("  [6]/[7] Smooth Unfold/Fold | [Up]/[Down] Flap Throttle +-5% | [C] Camera Angle")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=True
    ) as viewer:
        _apply_cam(viewer.cam, 0)
        pending_cam = {"idx": 0}
        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step()

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[1])))
            accum += dt_wall * slow_scale

            if _mujoco_active():
                if _vk_down(VK_7):
                    sim.data.ctrl[3] = min(SH_SWEEP_MAX_RAD, float(sim.data.ctrl[3]) + 0.90 * dt_wall)
                elif _vk_down(VK_6):
                    sim.data.ctrl[3] = max(0.0, float(sim.data.ctrl[3]) - 0.90 * dt_wall)

            # Sync camera preset if toggled via [C] or dragged via right Camera_Preset slider
            slider_cam = int(round(float(sim.data.ctrl[2]))) % len(CAM_PRESETS)
            if slider_cam != state["last_slider_cam"]:
                state["cam_idx"] = slider_cam
                state["last_slider_cam"] = slider_cam
                pending_cam["idx"] = slider_cam

            with viewer.lock():
                if pending_cam["idx"] is not None:
                    _apply_cam(viewer.cam, pending_cam["idx"])
                    pending_cam["idx"] = None
                while accum >= sim.dt:
                    tel = sim.step()
                    accum -= sim.dt

            cam_name = CAM_PRESETS[state["cam_idx"]][0]
            thr_pct = 100.0 * float(sim.data.ctrl[0])
            left_lbl = (
                "STAGE 1: FOLDABLE FEATHERED WINGS\n"
                "Wing Posture (Fold %)\n"
                "Live Span (Open -> Folded)\n"
                "Shoulder / Elbow / Wrist\n"
                "Prim Tip P10 / Sec S4\n"
                "Flap Throttle / Freq\n"
                "Root Twist / Alula Slot\n"
                "4-Bar Linkage Pin Error\n"
                "Camera View ([C] to switch)\n"
                "Keys: [Enter] [6/7] [Up/Dn]"
            )
            right_val = (
                "\n"
                f"{tel.fold_pct:5.1f}% folded ({fold_presets[state['fold_idx']][2] if abs(tel.fold_pct - fold_presets[state['fold_idx']][0]*100)<4 else 'CUSTOM'})\n"
                f"{tel.wingspan_m:5.2f} m  (1.50 m open <-> 0.39 m tucked)\n"
                f"{tel.shoulder_sweep_deg:4.0f} / {tel.elbow_fold_deg:4.0f} / {tel.wrist_fold_deg:4.0f} deg\n"
                f"{tel.p10_fan_deg:+5.0f} / {tel.s4_fan_deg:+5.0f} deg  (Dyneema fan cables)\n"
                f"{thr_pct:3.0f}% -> {tel.flap_hz:4.2f} Hz  ({tel.stroke_deg_l:+5.1f} deg)\n"
                f"{tel.twist_deg:+5.1f} / {tel.alula_deg:4.1f} deg\n"
                f"{tel.pin_err_mm:5.3f} mm\n"
                f"{cam_name}\n"
                "Fold / Speed / Flap / Camera"
            )
            viewer.set_texts([(
                mujoco.mjtFontScale.mjFONTSCALE_150,
                mujoco.mjtGridPos.mjGRID_TOPLEFT,
                left_lbl,
                right_val,
            )])
            viewer.sync()
            time.sleep(0.004)


if __name__ == "__main__":
    main()
