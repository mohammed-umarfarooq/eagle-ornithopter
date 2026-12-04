r"""
Milestone 3 Full Bird Live Simulation: Cliff Walk -> Cliff Drop / Jump -> Adaptive Flight (Flap / Soar / Swoop) -> Flare.
Hold-and-Release Controls (never sticky, zero MuJoCo key conflicts):
  - Ground (Cliff Plateau): [Hold Up] Walk alternating steps | [Hold Left/Right] Steer | Walk off cliff OR [Enter] Jump
  - Air: [Hold Left/Right] Steer/Bank (auto-levels on release) | [Hold 8/9] Climb/Dive | [Hold Up/Down] Flap Boost / Glide
  - [7] Landing Flare | [R] Reset to Cliff Overlook | Right Panel Sliders & Xbox Gamepad supported
"""
from __future__ import annotations

import ctypes
import sys
import time

import mujoco
import mujoco.viewer

from ..physics.aquila_flight_brain import AquilaFullSimulator


_IS_WIN = sys.platform.startswith("win")
VK_LEFT, VK_UP, VK_RIGHT, VK_DOWN = 0x25, 0x26, 0x27, 0x28
VK_8, VK_9 = 0x38, 0x39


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


class _XInputState(ctypes.Structure):
    _fields_ = [
        ("dwPacketNumber", ctypes.c_uint32),
        ("wButtons", ctypes.c_uint16),
        ("bLeftTrigger", ctypes.c_uint8),
        ("bRightTrigger", ctypes.c_uint8),
        ("sThumbLX", ctypes.c_int16),
        ("sThumbLY", ctypes.c_int16),
        ("sThumbRX", ctypes.c_int16),
        ("sThumbRY", ctypes.c_int16),
    ]


def _load_xinput():
    for dll in ("xinput1_4.dll", "xinput9_1_0.dll"):
        try:
            lib = ctypes.windll.LoadLibrary(dll)
            return lib.XInputGetState
        except OSError:
            continue
    return None


def _deadzone(val: int, dz: int = 4500) -> float:
    if abs(val) < dz:
        return 0.0
    sign = 1.0 if val > 0 else -1.0
    return sign * min(1.0, (abs(val) - dz) / (32767.0 - dz))


def main() -> None:
    sim = AquilaFullSimulator()
    xinput_fn = _load_xinput()
    gp_state = _XInputState()
    ui_state = {
        "perch": False,
        "reset_cam": False,
        "kb_thr_active": False,
        "kb_turn_active": False,
        "kb_pitch_active": False,
    }

    def key_cb(keycode: int) -> None:
        if keycode in (257, 335):  # Enter -> Jump Launch from Ground / Toggle Adaptive Cruise-Glide in Air
            if sim._phase in ("STAND_IDLE", "WALK"):
                sim.data.ctrl[0] = 0.90
                sim.data.ctrl[3] = 1.0
                ui_state["perch"] = False
            else:
                sim.data.ctrl[0] = 0.05 if float(sim.data.ctrl[0]) > 0.2 else 0.50
        elif keycode == ord("7"):  # Toggle Perch / Landing Flare
            ui_state["perch"] = not ui_state["perch"]
            sim.set_perch_request(ui_state["perch"])
        elif keycode == ord("6"):  # Center Steering & Pitch
            sim.data.ctrl[1] = 0.0
            sim.data.ctrl[2] = 0.0
        elif keycode == 269:  # End -> Cut Throttle
            sim.data.ctrl[0] = 0.0
        elif keycode in (259, ord("R"), ord("r")):  # Backspace / R -> Reset bird cleanly to Cliff Overlook
            sim.reset()
            ui_state["perch"] = False
            ui_state["reset_cam"] = True

    print("[Milestone 3] Aquila Orni-2 perched on Alpine Cliff Edge (+36 m overlooking valley)...")
    print("  Walk Off Cliff: Hold [Up] walk | Hold [Left/Right] steer | Step off edge OR [Enter] jump!")
    print("  Air Direction & Height: Hold [Left/Right] bank/turn | Hold [8/9] climb/dive | Hold [Up/Down] flap/glide | [7] Flare | [R] Reset")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=True
    ) as viewer:
        viewer.cam.lookat[:] = [3.10, 0.0, 36.15]
        viewer.cam.distance = 2.05
        viewer.cam.azimuth = 152.0
        viewer.cam.elevation = -14.0

        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step()

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[4])))
            accum += dt_wall * slow_scale

            if ui_state["reset_cam"]:
                viewer.cam.lookat[:] = [3.10, 0.0, 36.15]
                ui_state["reset_cam"] = False

            # Hold-and-release Windows keyboard polling (strictly when MuJoCo window is active; preserves UI sliders when idle)
            if _mujoco_active():
                up_dn, dn_dn = _vk_down(VK_UP), _vk_down(VK_DOWN)
                lt_dn, rt_dn = _vk_down(VK_LEFT), _vk_down(VK_RIGHT)
                k8_dn, k9_dn = _vk_down(VK_8), _vk_down(VK_9)

                if up_dn or dn_dn:
                    ui_state["kb_thr_active"] = True
                    if sim._phase in ("STAND_IDLE", "WALK"):
                        sim.data.ctrl[0] = 0.35 if up_dn else 0.0
                    else:
                        sim.data.ctrl[0] = 0.92 if up_dn else 0.05
                elif ui_state["kb_thr_active"]:
                    sim.data.ctrl[0] = 0.0 if sim._phase in ("STAND_IDLE", "WALK") else 0.50
                    ui_state["kb_thr_active"] = False

                if lt_dn or rt_dn:
                    ui_state["kb_turn_active"] = True
                    sim.data.ctrl[1] = (-0.85 if lt_dn else 0.0) + (0.85 if rt_dn else 0.0)
                elif ui_state["kb_turn_active"]:
                    sim.data.ctrl[1] = 0.0
                    ui_state["kb_turn_active"] = False

                if k8_dn or k9_dn:
                    ui_state["kb_pitch_active"] = True
                    sim.data.ctrl[2] = (0.75 if k8_dn else 0.0) + (-0.75 if k9_dn else 0.0)
                elif ui_state["kb_pitch_active"]:
                    sim.data.ctrl[2] = 0.0
                    ui_state["kb_pitch_active"] = False

            # Optional Xbox XInput gamepad polling
            if xinput_fn is not None and xinput_fn(0, ctypes.byref(gp_state)) == 0:
                if gp_state.bRightTrigger > 15 or abs(gp_state.sThumbLY) > 4500 or abs(gp_state.sThumbLX) > 4500:
                    sim.data.ctrl[0] = round(gp_state.bRightTrigger / 255.0, 2)
                    sim.data.ctrl[1] = round(_deadzone(gp_state.sThumbLX), 2)
                    sim.data.ctrl[2] = round(_deadzone(gp_state.sThumbLY), 2)
                if gp_state.wButtons & 0x1000:  # A button -> Jump Launch
                    sim.data.ctrl[3] = 1.0
                if gp_state.wButtons & 0x2000:  # B button -> Perch Flare
                    sim.set_perch_request(True)

            with viewer.lock():
                while accum >= sim.dt:
                    tel = sim.step()
                    accum -= sim.dt
                # Smooth chase tracking on bird's center without fighting mouse orbit/zoom
                viewer.cam.lookat[:] += 0.14 * (tel.pos_world - viewer.cam.lookat[:])

            tot_w = tel.motor_l.elec_power_w + tel.motor_r.elec_power_w
            left_lbl = (
                "  AQUILA M3 (CLIFF & FLIGHT)\n"
                "  Mode\n"
                "  Stick\n"
                "  Air / AGL\n"
                "  Aero\n"
                "  Attitude\n"
                "  Wings / Legs\n"
                "  Power / CG\n"
                "  Controls"
            )
            right_val = (
                "\n"
                f"{tel.mode}  ({slow_scale:.2f}x)\n"
                f"Walk/Thr {float(sim.data.ctrl[0])*100:3.0f}% | Turn {float(sim.data.ctrl[1]):+4.1f} | Pitch {float(sim.data.ctrl[2]):+4.1f}\n"
                f"{tel.airspeed_mps:5.2f} m/s  |  {tel.altitude_agl_m:5.2f} m AGL (Z={tel.pos_world[2]:4.1f}m)\n"
                f"L {tel.aero.lift_n:+5.1f} N | T {tel.aero.thrust_n:+5.1f} N | AoA {tel.aero.mean_aoa_deg:+4.1f} deg\n"
                f"P {tel.pitch_deg:+5.1f} | R {tel.roll_deg:+5.1f} | Y {tel.yaw_deg:+5.1f} deg\n"
                f"{tel.flap_hz:4.2f} Hz  |  Legs Tuck {tel.leg_retract_frac*100:3.0f}%\n"
                f"{tot_w:5.1f} W ({tel.motor_l.bus_voltage_v:.1f} V) | CG {tel.battery_slide_mm:+5.1f} mm\n"
                "[Hold Up] Walk / Boost | [Hold L/R] Steer | [8/9] Climb/Dive | [Enter] Jump | [R] Reset"
            )
            viewer.set_texts([
                (mujoco.mjtFontScale.mjFONTSCALE_100, mujoco.mjtGridPos.mjGRID_TOPLEFT, left_lbl, right_val),
            ])
            viewer.sync()
            time.sleep(max(0.001, (1.0 / 60.0) - (time.perf_counter() - now)))


if __name__ == "__main__":
    main()
