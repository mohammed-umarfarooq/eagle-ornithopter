r"""
Milestone 2 Interactive Wind-Tunnel & Wing Morphing Viewer.
Includes full 1.50 m stepped wings, wrist-fold, root twist, alula, P6-P10 tips,
sliding 145 g 3S LiPo battery + flexing XT60 leads, and live DeLaurier unsteady aerodynamics.
Run via:
  aquila_sim_v2\.venv_gpu\Scripts\python.exe -m aquila_sim_v2.assembly.viewers.run_m2_wings_aero
"""
from __future__ import annotations

import math
import time
import mujoco
import mujoco.viewer

from ..physics.aero_windtunnel_sim import WindTunnelSimulator


def main() -> None:
    sim = WindTunnelSimulator()
    # Start CALM in still air (0 m/s wind, 0% throttle) so nothing bounces before you test!
    sim.data.ctrl[1] = 0.0
    sim.data.ctrl[10] = 0.06
    mode_idx = {"i": 0}
    presets = [
        (0.00, 0.0, 0.05, "STILL BENCH (0% wind)"),
        (0.70, 9.0, 0.12, "CRUISE FLIGHT (3.4 Hz, 9 m/s)"),
        (1.00, 9.5, 0.14, "MAX CLIMB (4.5 Hz, 9.5 m/s)"),
    ]

    # Conflict-free Arrow & Enter keys + native Right-Panel MuJoCo Control sliders
    def key_cb(keycode: int) -> None:
        if keycode == 265:  # Up Arrow -> +5% throttle
            sim.data.ctrl[0] = min(1.0, round(float(sim.data.ctrl[0]) + 0.05, 2))
        elif keycode == 264:  # Down Arrow -> -5% throttle
            sim.data.ctrl[0] = max(0.0, round(float(sim.data.ctrl[0]) - 0.05, 2))
        elif keycode in (257, 335):  # Enter -> cycle Still Bench -> Cruise -> Climb
            mode_idx["i"] = (mode_idx["i"] + 1) % len(presets)
            thr, air, t_trim, _ = presets[mode_idx["i"]]
            sim.data.ctrl[0] = thr
            sim.data.ctrl[1] = air
            sim.data.ctrl[10] = t_trim
        elif keycode == 269:  # End -> Calm Still Air Stop
            mode_idx["i"] = 0
            sim.data.ctrl[0] = 0.0
            sim.data.ctrl[1] = 0.0

    print("[Milestone 2 Wings & Aero] Starting CALM on tall 0.92 m wind-tunnel gimbal...")
    print("  Press [Enter] to toggle Cruise (3.4 Hz + 9.0 m/s wind) -> Climb (4.5 Hz) -> Still Stop")
    print("  Use [Up/Down] for Throttle +-5%, or open RIGHT [Control] panel for all sliders!")

    with mujoco.viewer.launch_passive(
        sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=True
    ) as viewer:
        viewer.cam.lookat[:] = [-0.04, 0.0, 0.92]
        viewer.cam.distance = 1.35
        viewer.cam.azimuth = 138.0
        viewer.cam.elevation = -16.0

        last_wall = time.perf_counter()
        accum = 0.0
        tel = sim.step()

        while viewer.is_running():
            now = time.perf_counter()
            dt_wall = min(0.05, now - last_wall)
            last_wall = now
            slow_scale = max(0.05, min(1.0, float(sim.data.ctrl[4])))
            accum += dt_wall * slow_scale

            with viewer.lock():
                while accum >= sim.dt:
                    tel = sim.step()
                    accum -= sim.dt
                viewer.cam.lookat[2] += 0.12 * ((0.92 + tel.heave_m) - viewer.cam.lookat[2])

            ml, mr = tel.motor_l, tel.motor_r
            tot_w = ml.elec_power_w + mr.elec_power_w
            tail_deg = math.degrees(float(sim.data.qpos[sim.q_tail_p]))
            thr_cmd = float(sim.data.ctrl[0])
            left_lbl = (
                "MILESTONE 2: MORPHING WINGS, AERO & CG RAIL\n"
                "Pilot Throttle / Wind\n"
                "Flap Freq (Max 4.5Hz Gov)\n"
                "Lift / Weight (0.95 kg)\n"
                "Thrust / AoA / Roll\n"
                "Height Change / Pitch\n"
                "Battery CG Slide\n"
                "Fold / Twist / Alula / Tail\n"
                "Pack V / Total Power\n"
                "Quick Keys / Right Control"
            )
            right_val = (
                "\n"
                f"{thr_cmd * 100:4.0f}%  |  Wind {float(sim.data.ctrl[1]):4.1f} m/s  ({slow_scale:.2f}x)\n"
                f"{tel.flap_hz:4.2f} Hz  |  L {tel.stroke_deg_l:+5.1f} / R {tel.stroke_deg_r:+5.1f} deg\n"
                f"{tel.aero.lift_n:+6.2f} N / 9.32 N\n"
                f"{tel.aero.thrust_n:+5.2f} N  |  AoA {tel.aero.mean_aoa_deg:+5.1f} | Roll {tel.roll_deg:+4.1f}\n"
                f"{tel.heave_m:+5.2f} m  |  Pitch {tel.pitch_deg:+5.1f} deg\n"
                f"{tel.battery_slide_mm:+5.1f} mm (+fwd = nose down)\n"
                f"{tel.wrist_fold_deg:4.1f} / {tel.twist_deg:+4.1f} / {tel.alula_deg:4.1f} / {tail_deg:+4.1f} deg\n"
                f"{ml.bus_voltage_v:5.2f} V  |  {tot_w:6.1f} W\n"
                "[Enter] Cruise/Climb | [Up/Dn] Throttle | [Control] Sliders"
            )
            viewer.set_texts([
                (mujoco.mjtFontScale.mjFONTSCALE_100, mujoco.mjtGridPos.mjGRID_TOPLEFT, left_lbl, right_val),
            ])
            viewer.sync()
            time.sleep(max(0.001, (1.0 / 60.0) - (time.perf_counter() - now)))


if __name__ == "__main__":
    main()
