r"""
Stage 2 Interactive Viewer: Motorized EPFL RAVEN Bipedal Walking Legs Bench.
Launch via:
  aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.viewers.run_stage2_leg_bench

Hold-and-Release Controls (zero fake thrusters, pure foot-ground walking & jump!):
  - [Hold Up]    : Walk alternating steps forward (release -> stable stand!)
  - [Hold L / R] : Steer Left / Right while walking
  - [Enter]      : Crouch & Catapult Jump purely off leg motors + ankle springs!
  - [7]          : Toggle Talon Claw Curl (Open Walk <-> Perched Grip)
  - [8]          : Toggle Flight Leg Tuck Posture (test retraction mechanics!)
  - [C]          : Switch Camera Angle (Follow Side -> Close-Up Servos/Pushrod -> Front Stance)
  - [End]        : Reset upright on floor
"""
from __future__ import annotations

import ctypes
import sys
import time

import mujoco
import mujoco.viewer

from ..physics.stage2_leg_bench_sim import Stage2LegBenchSim

_IS_WIN = sys.platform.startswith("win")
VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN = 0x25, 0x26, 0x27, 0x28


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


CAM_MODES = [
    ("DYNAMIC FOLLOW 3/4", 0.72, 134.0, -18.0),
    ("HIP & KNEE SERVO CLOSE-UP", 0.34, 92.0, -14.0),
    ("FRONT WEIGHT-SHIFT STANCE", 0.62, 176.0, -12.0),
]


def main() -> None:
    sim = Stage2LegBenchSim()
    ui = {"cam": 0, "tuck": False, "grip": False}

    def key_cb(keycode: int) -> None:
        if keycode in (257, 335):  # Enter -> Crouch & Catapult Jump
            sim.data.ctrl[2] = 1.0
        elif keycode in (ord("c"), ord("C")):
            ui["cam"] = (ui["cam"] + 1) % len(CAM_MODES)
        elif keycode == ord("7"):
            ui["grip"] = not ui["grip"]
            sim.set_talon_grip(ui["grip"])
        elif keycode == ord("8"):
            ui["tuck"] = not ui["tuck"]
            sim.set_flight_tuck(ui["tuck"])
        elif keycode == 269:  # End -> Reset standing cleanly
            ui["tuck"] = False
            ui["grip"] = False
            sim.reset()

    print("[Stage 2 RAVEN Legs] Ready! Pure ground-contact walking (0 fake thrusters).")
    print("  [Hold Up] Walk | [Hold Left/Right] Steer | [Enter] Catapult Jump | [7] Talon Grip | [C] Cam")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=True
    ) as viewer:
        viewer.cam.lookat[:] = [float(sim.data.xpos[sim.id_chassis][0]), 0.0, 0.14]
        viewer.cam.distance = CAM_MODES[0][1]
        viewer.cam.azimuth = CAM_MODES[0][2]
        viewer.cam.elevation = CAM_MODES[0][3]

        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step()

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[3])))
            accum += dt_wall * slow_scale

            if _mujoco_active():
                if _vk_down(VK_UP):
                    sim.data.ctrl[0] = 0.70
                elif _vk_down(VK_DOWN):
                    sim.data.ctrl[0] = 0.0
                else:
                    sim.data.ctrl[0] = 0.0

                if _vk_down(VK_LEFT):
                    sim.data.ctrl[1] = -0.80
                elif _vk_down(VK_RIGHT):
                    sim.data.ctrl[1] = +0.80
                else:
                    sim.data.ctrl[1] = 0.0

            with viewer.lock():
                while accum >= sim.dt:
                    tel = sim.step()
                    accum -= sim.dt
                viewer.cam.lookat[0] += 0.14 * (float(tel.pos_world[0]) - viewer.cam.lookat[0])
                viewer.cam.lookat[1] += 0.14 * (float(tel.pos_world[1]) - viewer.cam.lookat[1])
                viewer.cam.lookat[2] += 0.14 * (max(0.11, float(tel.pos_world[2]) - 0.07) - viewer.cam.lookat[2])
                _, dist, azim, elev = CAM_MODES[ui["cam"]]
                if ui["cam"] != 0:
                    viewer.cam.distance = dist
                    viewer.cam.azimuth = azim + tel.yaw_deg
                    viewer.cam.elevation = elev

            left_lbl = (
                "STAGE 2: MOTORIZED RAVEN LEGS BENCH\n"
                "Mode / Leg State\n"
                "Walk Distance / Clearance\n"
                "Roll / Pitch / Yaw\n"
                "Hip / Knee / Ankle (L)\n"
                "Talon Claws / Mass\n"
                "Camera Mode ([C])\n"
                "Keys: [Up] [L/R] [Enter] [7] [8]"
            )
            right_val = (
                "\n"
                f"{tel.mode}  (Zero Fake Forces)\n"
                f"{tel.forward_dist_m:+5.2f} m  |  Feet AGL {tel.foot_clearance_m*100:+4.1f} cm\n"
                f"{tel.roll_deg:+4.1f} / {tel.pitch_deg:+4.1f} / {tel.yaw_deg:+5.1f} deg\n"
                f"{tel.hip_l_deg:+4.0f} / {tel.knee_l_deg:+4.0f} / {tel.ankle_l_deg:+4.0f} deg\n"
                f"{tel.talon_grip_deg:4.0f} deg  |  {sim.total_mass_kg:.3f} kg\n"
                f"{CAM_MODES[ui['cam']][0]}\n"
                "Walk / Steer / Jump / Claws / Tuck"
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
