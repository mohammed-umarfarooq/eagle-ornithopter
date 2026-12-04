r"""
Step 1 Interactive Motor Test Bench Viewer.
Run via:
  aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.step01_motor.run_step01_motor
"""
from __future__ import annotations

import time
import mujoco
import mujoco.viewer

from .motor_sim import MotorBenchSimulator


def main() -> None:
    sim = MotorBenchSimulator()
    presets = (0.0, 0.10, 0.25, 0.50, 0.75, 1.0)
    state = {
        "throttle": 0.0,
        "load_on": False,
        "slow_mo": False,
    }

    # Conflict-free GLFW key bindings (avoids MuJoCo's built-in 0..5, W, S, T, L, F, Space hotkeys)
    def key_cb(keycode: int) -> None:
        if keycode == 265:  # Up Arrow
            state["throttle"] = min(1.0, round(state["throttle"] + 0.05, 2))
        elif keycode == 264:  # Down Arrow
            state["throttle"] = max(0.0, round(state["throttle"] - 0.05, 2))
        elif keycode in (257, 335):  # Enter / Numpad Enter: cycle presets
            nxt = next((p for p in presets if p > state["throttle"] + 0.01), 0.0)
            state["throttle"] = nxt
        elif keycode in (ord("6"), 269):  # 6 or End: Cut Throttle (Coast to stop)
            state["throttle"] = 0.0
        elif keycode in (ord("7"), 268):  # 7 or Home: 50% Quick Spin
            state["throttle"] = 0.50
        elif keycode in (ord("8"), 297):  # 8 or F8: Slow-Mo toggle
            state["slow_mo"] = not state["slow_mo"]
        elif keycode in (ord("9"), 298):  # 9 or F9: Dyno Load Brake toggle
            state["load_on"] = not state["load_on"]

    print("[Step 1 Motor Bench] Opening live MuJoCo 3D viewer...")
    print("  Up / Down Arrow : Throttle +-5%   |   Enter : Cycle 10/25/50/75/100/0%")
    print("  7 or Home : 50% Test Spin   |   6 or End : Cut to 0% (Coast)")
    print("  8 or F8   : Slow-Mo (0.05x) |   9 or F9  : Toggle 0.06 Nm Wing Load Brake")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=False
    ) as viewer:
        # Frame tightly on the test bench motor
        viewer.cam.lookat[:] = [0.004, 0.0, 0.045]
        viewer.cam.distance = 0.16
        viewer.cam.azimuth = 140.0
        viewer.cam.elevation = -22.0

        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step(0.0, 0.0)

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            scale = 0.05 if state["slow_mo"] else 1.0
            accum += dt_wall * scale

            load_nm = 0.060 if state["load_on"] else 0.0
            with viewer.lock():
                while accum >= sim.dt:
                    tel = sim.step(state["throttle"], brake_load_nm=load_nm)
                    accum -= sim.dt

            loss_w = tel.copper_loss_w + tel.iron_loss_w
            load_txt = (
                "0.060 N*m (WING LOAD ON)"
                if state["load_on"]
                else "0.000 N*m (EMPTY SHAFT - press 9/F9)"
            )
            speed_mode_txt = (
                "0.05x SLOW-MO (easy to see spin)"
                if state["slow_mo"]
                else "1.00x REAL-TIME (press 8/F8 for Slow-Mo)"
            )
            if state["load_on"]:
                shaft_txt = f"{tel.mech_power_w:6.1f} W  ({tel.efficiency * 100:4.1f}% eff)"
            elif tel.rpm > 10.0:
                shaft_txt = f"{tel.mech_power_w:6.1f} W  (no load attached yet)"
            else:
                shaft_txt = "  0.0 W  (stopped)"

            left_lbl = (
                "STEP 1: SUNNYSKY X2830-1000KV MOTOR\n"
                "Throttle Command\n"
                "Time Scale\n"
                "Shaft Brake Load\n"
                "Motor Speed\n"
                "3S Battery Voltage\n"
                "Phase / Battery Amps\n"
                "Battery Input Power\n"
                "Motor Heat + Drag\n"
                "Shaft Output Power\n"
                "Motor Temp"
            )
            right_val = (
                "\n"
                f"{tel.throttle * 100:5.0f} %\n"
                f"{speed_mode_txt}\n"
                f"{load_txt}\n"
                f"{tel.rpm:7.0f} RPM ({tel.omega_rad_s:6.1f} rad/s)\n"
                f"{tel.bus_voltage_v:5.2f} V (Back-EMF {tel.back_emf_v:5.2f} V)\n"
                f"{tel.phase_current_a:5.2f} A  /  {tel.bus_current_a:5.2f} A\n"
                f"{tel.elec_power_w:6.1f} W\n"
                f"{loss_w:6.1f} W\n"
                f"{shaft_txt}\n"
                f"{tel.temp_c:5.1f} C"
            )
            ctrl_txt = (
                "CONTROLS (NO MUJOCO CONFLICTS)\n"
                "[Up / Down]   Throttle +5% / -5%\n"
                "[Enter]       Cycle 10/25/50/75/100/0%\n"
                "[7 / Home]    50% Test Spin\n"
                "[6 / End]     Cut to 0% (Coast Stop)\n"
                "[8 / F8]      Toggle Slow-Mo (0.05x)\n"
                "[9 / F9]      Toggle Load Brake (0.06 Nm)\n"
                "[Mouse]       Drag Orbit / Scroll Zoom"
            )
            viewer.set_texts([
                (mujoco.mjtFontScale.mjFONTSCALE_150, mujoco.mjtGridPos.mjGRID_TOPLEFT, left_lbl, right_val),
                (mujoco.mjtFontScale.mjFONTSCALE_100, mujoco.mjtGridPos.mjGRID_TOPRIGHT, ctrl_txt, ""),
            ])
            viewer.sync()
            time.sleep(max(0.001, (1.0 / 60.0) - (time.perf_counter() - now)))


if __name__ == "__main__":
    main()
