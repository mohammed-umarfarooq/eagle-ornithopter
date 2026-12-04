r"""
Stage 3 Interactive Lab Viewer: Combined Stage 1 Folding Feathered Wings + Stage 2 RAVEN Legs + Dynamic Chase Camera.
Launch via:
  aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.viewers.run_stage3_integrated_bench

Controls (Hold-and-Release + Zero Conflicts):
  - [Hold Up]        : Ground Walk Forward (wings tucked 0.37 m) / In Air Flap Boost
  - [Hold L / R]     : Ground Steer Left & Right / In Air Bank & Turn
  - [Enter]          : Crouch & Catapult Jump Launch (spreads wings + takes off in lab wind!)
  - [T]              : Toggle Lab Headwind Breeze (0.0 m/s Floor Walk <-> 8.5 m/s Takeoff & Flight Test!)
  - [6] / [7]        : Hold to manually test Wing Fold/Open live (or [0] clear back to auto wing mode)
  - [Hold 8 / 9]     : Climb / M-Swoop Dive in Air | [F] Toggle Landing Flare & Claws
  - [C]              : Cycle Dynamic Camera (`CHASE BEHIND` -> `SIDE WING/LEG` -> `TOP PLANFORM` -> `NOSE FPV`)
  - [End]            : Reset Upright on Lab Floor
"""
from __future__ import annotations

import ctypes
import math
import sys
import time

import mujoco
import mujoco.viewer

from ..physics.stage3_integrated_sim import Stage3IntegratedSim

_IS_WIN = sys.platform.startswith("win")
VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN = 0x25, 0x26, 0x27, 0x28
VK_6, VK_7, VK_8, VK_9 = 0x36, 0x37, 0x38, 0x39

CAM_MODES = [
    ("DYNAMIC CHASE (FOLLOW)", 1.35, -16.0),
    ("SIDE WING+LEG CLOSE-UP", 0.92, -12.0),
    ("TOP PLANFORM OVERVIEW", 1.55, -72.0),
    ("BIRD NOSE FPV", 0.08, -6.0),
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


def main() -> None:
    sim = Stage3IntegratedSim()
    ui = {"cam": 0, "wind_on": False, "flare": False, "last_yaw": 0.0, "cam_init": False}

    def key_cb(keycode: int) -> None:
        if keycode in (257, 335):  # Enter -> Jump / In-Air Toggle Flap vs Soar
            if sim._phase in ("STAND", "WALK"):
                sim.trigger_jump()
                if ui["wind_on"]:
                    sim.data.ctrl[0] = 0.80
            else:
                sim.data.ctrl[0] = 0.05 if float(sim.data.ctrl[0]) > 0.2 else 0.75
        elif keycode in (ord("t"), ord("T")):
            ui["wind_on"] = not ui["wind_on"]
            sim.data.ctrl[3] = 8.5 if ui["wind_on"] else 0.0
        elif keycode in (ord("c"), ord("C")):
            ui["cam"] = (ui["cam"] + 1) % len(CAM_MODES)
            ui["cam_init"] = True
        elif keycode in (ord("f"), ord("F")):
            ui["flare"] = not ui["flare"]
            sim.set_perch_request(ui["flare"])
        elif keycode == ord("0"):
            sim.set_manual_fold(None)
        elif keycode == 269:  # End -> Reset cleanly on lab floor
            ui["flare"] = False
            sim.reset()
            sim.data.ctrl[3] = 8.5 if ui["wind_on"] else 0.0
            ui["cam_init"] = True

    print("[Stage 3 Clean Lab Bird] Ready on 30m x 30m floor!")
    print("  [Hold Up] Walk / [L/R] Steer | [Enter] Jump | [T] Toggle 8.5 m/s Lab Breeze | [6/7] Fold | [C] Cam")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=True
    ) as viewer:
        viewer.cam.lookat[:] = [0.0, 0.0, 0.20]
        viewer.cam.distance = CAM_MODES[0][1]
        viewer.cam.azimuth = 152.0
        viewer.cam.elevation = CAM_MODES[0][2]

        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step()
        ui["last_yaw"] = tel.yaw_deg

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[4])))
            accum += dt_wall * slow_scale

            if _mujoco_active():
                if _vk_down(VK_UP):
                    sim.data.ctrl[0] = 0.78
                elif _vk_down(VK_DOWN):
                    sim.data.ctrl[0] = 0.0
                elif sim._phase in ("STAND", "WALK"):
                    sim.data.ctrl[0] = 0.0

                if _vk_down(VK_LEFT):
                    sim.data.ctrl[1] = -0.85
                elif _vk_down(VK_RIGHT):
                    sim.data.ctrl[1] = +0.85
                else:
                    sim.data.ctrl[1] = 0.0

                if _vk_down(VK_8):
                    sim.data.ctrl[2] = +0.75
                elif _vk_down(VK_9):
                    sim.data.ctrl[2] = -0.75
                else:
                    sim.data.ctrl[2] = 0.0

                if _vk_down(VK_6) or _vk_down(VK_7):
                    cur = 0.01 * tel.fold_pct if sim._manual_fold_override is None else sim._manual_fold_override
                    step_f = -0.9 * dt_wall if _vk_down(VK_6) else +0.9 * dt_wall
                    sim.set_manual_fold(cur + step_f)

            with viewer.lock():
                while accum >= sim.dt:
                    tel = sim.step()
                    accum -= sim.dt

                cm = ui["cam"]
                if cm == 3:  # Nose FPV
                    fpv = sim.data.site_xpos[sim.site_fpv]
                    fwd = sim.data.xmat[sim.id_airframe].reshape(3, 3)[:, 0]
                    viewer.cam.lookat[:] = fpv + 2.0 * fwd
                    viewer.cam.distance = 0.06
                    viewer.cam.azimuth = tel.yaw_deg + 180.0
                    viewer.cam.elevation = -4.0 + tel.pitch_deg
                else:
                    target = [float(tel.pos_world[0]), float(tel.pos_world[1]), max(0.18, float(tel.pos_world[2]) - 0.02)]
                    for k in range(3):
                        viewer.cam.lookat[k] += 0.16 * (target[k] - viewer.cam.lookat[k])
                    if ui["cam_init"]:
                        viewer.cam.distance = CAM_MODES[cm][1]
                        viewer.cam.elevation = CAM_MODES[cm][2]
                        viewer.cam.azimuth = tel.yaw_deg + (165.0 if cm == 0 else (95.0 if cm == 1 else 180.0))
                        ui["cam_init"] = False
                    elif cm == 0:
                        # Follow heading turns softly so mouse orbit always remains responsive!
                        dyaw = (tel.yaw_deg - ui["last_yaw"] + 180.0) % 360.0 - 180.0
                        if abs(dyaw) > 0.01:
                            viewer.cam.azimuth += 0.75 * dyaw
                ui["last_yaw"] = tel.yaw_deg

            wind_mps = float(sim.data.ctrl[3])
            left_lbl = (
                "STAGE 3: CLEAN LAB INTEGRATED EAGLE\n"
                "Mode / Lab Breeze\n"
                "Height / Speed / Pin Err\n"
                "Wing Span / Fold %\n"
                "Flap Freq / Lift vs Wt\n"
                "Pos (X, Y) / Yaw\n"
                "Camera ([C] to cycle)\n"
                "Walk/Flap[Up] Turn[L/R] Jump[Ent]\n"
                "Airflow[T] Up[8] Dive[9] Land[F]"
            )
            right_val = (
                "\n"
                f"{tel.mode}  |  Breeze {wind_mps:4.1f} m/s ([T])\n"
                f"{tel.altitude_m:4.2f} m  |  {tel.airspeed_mps:4.1f} m/s  |  {tel.pin_err_mm:.3f} mm\n"
                f"{tel.wingspan_m:4.2f} m  |  {tel.fold_pct:4.0f}% folded {'(MANUAL [0]=Auto)' if sim._manual_fold_override is not None else ''}\n"
                f"{tel.flap_hz:4.2f} Hz  |  {tel.aero.lift_n:+5.1f} / 9.3 N\n"
                f"({tel.pos_world[0]:+5.2f}, {tel.pos_world[1]:+5.2f}) m  |  {tel.yaw_deg:+5.1f} deg\n"
                f"{CAM_MODES[ui['cam']][0]}\n"
                "Fold[6/7] Auto[0] Cam[C] Reset[End]\n"
                "4-DOF Tail + Zero Fake Ground Forces"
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
