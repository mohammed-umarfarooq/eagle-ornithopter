r"""
Milestone 1 Interactive Lab Viewer: Dual Sunnysky X2830 Motors + 24:1 Spur Gears + Closed-Loop 4-Bar Linkage.
Uses MuJoCo's native right-side Control Sliders (zero key conflicts!) plus Up/Down arrows for quick throttle.
Run via:
  aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.viewers.run_m1_drivetrain
"""
from __future__ import annotations

import time
import mujoco
import mujoco.viewer

from ..physics.powertrain_drive import DrivetrainSimulator


def main() -> None:
    sim = DrivetrainSimulator()

    # Only bind Up / Down / Enter / End arrows (100% conflict-free with MuJoCo Simulate shortcuts)
    def key_cb(keycode: int) -> None:
        if keycode == 265:  # Up Arrow -> +5% throttle
            sim.data.ctrl[0] = min(1.0, round(float(sim.data.ctrl[0]) + 0.05, 2))
        elif keycode == 264:  # Down Arrow -> -5% throttle
            sim.data.ctrl[0] = max(0.0, round(float(sim.data.ctrl[0]) - 0.05, 2))
        elif keycode in (257, 335):  # Enter -> cycle 0 -> 25 -> 40 (cruise) -> 75 -> 100
            presets = (0.0, 0.25, 0.40, 0.75, 1.0)
            cur = float(sim.data.ctrl[0])
            sim.data.ctrl[0] = next((p for p in presets if p > cur + 0.01), 0.0)
        elif keycode == 269:  # End -> Cut throttle 0%
            sim.data.ctrl[0] = 0.0

    print("[Milestone 1 Drivetrain] Opening MuJoCo Lab Viewer with Native Control Sliders...")
    print("  Drag sliders in RIGHT UI panel: Throttle, Roll_Diff, Wing_Load_Nm, SlowMo")
    print("  Or use conflict-free keys: [Up/Down] Throttle +-5% | [Enter] Presets | [End] 0%")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=True
    ) as viewer:
        viewer.cam.lookat[:] = [0.005, 0.0, 0.175]
        viewer.cam.distance = 0.54
        viewer.cam.azimuth = 138.0
        viewer.cam.elevation = -16.0

        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step()

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[3])))
            accum += dt_wall * slow_scale

            with viewer.lock():
                while accum >= sim.dt:
                    tel = sim.step()
                    accum -= sim.dt

            ml, mr = tel.motor_l, tel.motor_r
            tot_elec = ml.elec_power_w + mr.elec_power_w
            tot_amps = ml.bus_current_a + mr.bus_current_a
            left_lbl = (
                "MILESTONE 1: 24:1 GEARBOX + 4-BAR LINKAGE\n"
                "Throttle / Time Scale\n"
                "Motors (L / R RPM)\n"
                "Flap Freq (L / R Hz)\n"
                "Wing Stroke Angle (L / R)\n"
                "4-Bar Pin Error (L / R)\n"
                "3S Pack V / Total Amps\n"
                "Total Battery Input\n"
                "Controls (Right Panel Sliders)"
            )
            right_val = (
                "\n"
                f"{ml.throttle * 100:4.0f}% L / {mr.throttle * 100:4.0f}% R   ({slow_scale:.2f}x)\n"
                f"{ml.rpm:6.0f} / {mr.rpm:6.0f} RPM (24:1)\n"
                f"{tel.flap_hz_l:5.2f} / {tel.flap_hz_r:5.2f} Hz\n"
                f"{tel.stroke_deg_l:+5.1f} deg / {tel.stroke_deg_r:+5.1f} deg\n"
                f"{tel.pin_err_mm_l:4.2f} mm / {tel.pin_err_mm_r:4.2f} mm\n"
                f"{ml.bus_voltage_v:5.2f} V  /  {tot_amps:5.2f} A\n"
                f"{tot_elec:6.1f} W\n"
                "[Up/Down] +-5%  |  [Enter] Presets  |  Right UI Sliders"
            )
            viewer.set_texts([
                (mujoco.mjtFontScale.mjFONTSCALE_100, mujoco.mjtGridPos.mjGRID_TOPLEFT, left_lbl, right_val),
            ])
            viewer.sync()
            time.sleep(max(0.001, (1.0 / 60.0) - (time.perf_counter() - now)))


if __name__ == "__main__":
    main()
