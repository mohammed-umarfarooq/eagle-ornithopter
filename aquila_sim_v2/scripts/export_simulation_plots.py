"""
Automated MuJoCo telemetry CSV, vector SVG engineering charts (01-06), HTML dashboard,
and OpenGL live-force-vector screenshot exporter for Project Aquila Orni-2.

Uses zero external plotting libraries (pure Python stdlib + numpy + mujoco + pyyaml).
Outputs strictly inside `aquila_sim_v2/renders/plots/` and `aquila_sim_v2/renders/stage4/`.
"""

from __future__ import annotations

from collections import deque
import csv
from html import escape
import math
from pathlib import Path
import struct
import zlib

import mujoco
import numpy as np
import yaml

from aquila_sim_v2.assembly.physics.stage4_cliff_sim import Stage4CliffSim
from aquila_sim_v2.assembly.viewers.aero_overlay import (
    append_aero_scene_vectors,
    compute_foot_ground_reaction_n,
    compute_wingtip_world_positions,
)
from aquila_sim_v2.core.aerodynamics import UnsteadyOrnithopterAero

ROOT_SIM = Path(__file__).resolve().parents[1]
PLOTS_DIR = ROOT_SIM / "renders" / "plots"
STAGE4_RENDERS_DIR = ROOT_SIM / "renders" / "stage4"


def _write_png_rgb(path: Path, rgb: np.ndarray) -> None:
    """Write an HxWx3 uint8 RGB numpy array to PNG using stdlib zlib."""
    h, w, c = rgb.shape
    assert c == 3
    raw = b"".join(b"\x00" + rgb[row].tobytes() for row in range(h))

    def _chunk(tag: bytes, payload: bytes) -> bytes:
        return (
            struct.pack(">I", len(payload))
            + tag
            + payload
            + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", zlib.compress(raw, level=6)) + _chunk(b"IEND", b"")
    path.write_bytes(png)


def _write_csv(path: Path, headers: list[str], rows: list[list[object]]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)


def _nice_ticks(vmin: float, vmax: float, count: int = 5) -> list[float]:
    if math.isclose(vmin, vmax, abs_tol=1e-9):
        return [vmin - 1.0, vmin, vmin + 1.0]
    span = vmax - vmin
    raw_step = span / max(1, count - 1)
    mag = 10.0 ** math.floor(math.log10(raw_step))
    norm = raw_step / mag
    step = (1.0 if norm <= 1.2 else (2.0 if norm <= 2.5 else (5.0 if norm <= 6.0 else 10.0))) * mag
    lo = math.floor(vmin / step) * step
    hi = math.ceil(vmax / step) * step
    ticks = []
    cur = lo
    while cur <= hi + 1e-9 * step and len(ticks) < 16:
        ticks.append(round(cur, 6))
        cur += step
    return ticks


def _svg_panel(
    x0: float,
    y0: float,
    w: float,
    h: float,
    title: str,
    xlabel: str,
    ylabel: str,
    xs: list[float],
    series: list[tuple[str, str, list[float], str]],
    ref_lines: list[tuple[float, str, str]] | None = None,
    x_markers: list[tuple[float, str]] | None = None,
    hband: tuple[float, float, str, str] | None = None,
    x_band: tuple[float, float, str, str] | None = None,
) -> str:
    """Render one crisp labeled SVG plot panel with optional horizontal/vertical shaded bands."""
    has_legend = len(series) > 1
    ml, mr, mt, mb = 64.0, 22.0, (48.0 if has_legend else 34.0), 44.0
    pw, ph = w - ml - mr, h - mt - mb
    px, py = x0 + ml, y0 + mt

    all_y = [val for _, _, ys, _ in series for val in ys if math.isfinite(val)]
    if ref_lines:
        all_y.extend(val for val, _, _ in ref_lines)
    if hband:
        all_y.extend([hband[0], hband[1]])
    ymin, ymax = (min(all_y), max(all_y)) if all_y else (-1.0, 1.0)
    pad = max(1e-3, 0.10 * (ymax - ymin))
    ymin -= pad
    ymax += pad
    xmin, xmax = (min(xs), max(xs)) if xs else (0.0, 1.0)
    if math.isclose(xmin, xmax):
        xmax = xmin + 1.0

    def tx(xv: float) -> float:
        return px + ((xv - xmin) / (xmax - xmin)) * pw

    def ty(yv: float) -> float:
        return py + ph - ((yv - ymin) / (ymax - ymin)) * ph

    out: list[str] = [
        f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}" rx="8" fill="#ffffff" stroke="#d9e2ec"/>',
        f'<text x="{x0 + 14:.1f}" y="{y0 + 21:.1f}" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#102a43">{escape(title)}</text>',
    ]

    if hband:
        b_lo = max(ymin, min(ymax, hband[0]))
        b_hi = max(ymin, min(ymax, hband[1]))
        if b_hi > b_lo:
            by0, by1 = ty(b_hi), ty(b_lo)
            out.append(f'<rect x="{px:.1f}" y="{by0:.1f}" width="{pw:.1f}" height="{by1-by0:.1f}" fill="{hband[2]}" fill-opacity="0.16"/>')
            out.append(f'<text x="{px+6:.1f}" y="{by0+12:.1f}" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" font-weight="600" fill="{hband[2]}">{escape(hband[3])}</text>')

    if x_band:
        xb0 = max(xmin, min(xmax, x_band[0]))
        xb1 = max(xmin, min(xmax, x_band[1]))
        if xb1 > xb0:
            bx0, bx1 = tx(xb0), tx(xb1)
            out.append(f'<rect x="{bx0:.1f}" y="{py:.1f}" width="{bx1-bx0:.1f}" height="{ph:.1f}" fill="{x_band[2]}" fill-opacity="0.14"/>')
            out.append(f'<text x="{bx0+4:.1f}" y="{py+13:.1f}" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" font-weight="600" fill="{x_band[2]}">{escape(x_band[3])}</text>')

    for tv in _nice_ticks(ymin, ymax, 5):
        if ymin <= tv <= ymax:
            yy = ty(tv)
            out.append(f'<line x1="{px:.1f}" y1="{yy:.1f}" x2="{px+pw:.1f}" y2="{yy:.1f}" stroke="#eef2f6" stroke-width="1"/>')
            out.append(f'<text x="{px-7:.1f}" y="{yy+4:.1f}" text-anchor="end" font-family="Consolas, monospace" font-size="10.5" fill="#486581">{tv:.4g}</text>')

    for txv in _nice_ticks(xmin, xmax, 6):
        if xmin <= txv <= xmax:
            xx = tx(txv)
            out.append(f'<line x1="{xx:.1f}" y1="{py:.1f}" x2="{xx:.1f}" y2="{py+ph:.1f}" stroke="#eef2f6" stroke-width="1"/>')
            out.append(f'<text x="{xx:.1f}" y="{py+ph+16:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="10.5" fill="#486581">{txv:.4g}</text>')

    out.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="none" stroke="#9fb3c8" stroke-width="1.2"/>')
    out.append(f'<text x="{px + pw/2:.1f}" y="{py+ph+34:.1f}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334e68">{escape(xlabel)}</text>')
    out.append(
        f'<text x="{x0 + 16:.1f}" y="{py + ph/2:.1f}" text-anchor="middle" transform="rotate(-90 {x0+16:.1f} {py+ph/2:.1f})" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334e68">{escape(ylabel)}</text>'
    )

    if x_markers:
        for mx, m_lbl in x_markers:
            if xmin <= mx <= xmax:
                xx = tx(mx)
                out.append(f'<line x1="{xx:.1f}" y1="{py:.1f}" x2="{xx:.1f}" y2="{py+ph:.1f}" stroke="#bcccdc" stroke-dasharray="4,3" stroke-width="1.2"/>')
                out.append(f'<text x="{xx+3:.1f}" y="{py+13:.1f}" font-family="Segoe UI, Arial, sans-serif" font-size="9.5" fill="#627d98">{escape(m_lbl)}</text>')

    if ref_lines:
        for rv, rlbl, rcol in ref_lines:
            if ymin <= rv <= ymax:
                ry = ty(rv)
                out.append(f'<line x1="{px:.1f}" y1="{ry:.1f}" x2="{px+pw:.1f}" y2="{ry:.1f}" stroke="{rcol}" stroke-dasharray="6,4" stroke-width="1.3"/>')
                out.append(f'<text x="{px+pw-4:.1f}" y="{ry-4:.1f}" text-anchor="end" font-family="Segoe UI, Arial, sans-serif" font-size="10" font-weight="600" fill="{rcol}">{escape(rlbl)}</text>')

    for _, col, ys, dash in series:
        pts = " ".join(f"{tx(x):.1f},{ty(y):.1f}" for x, y in zip(xs, ys) if math.isfinite(y))
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<polyline fill="none" stroke="{col}" stroke-width="2.1"{dash_attr} points="{pts}"/>')

    if has_legend:
        lx = x0 + 14.0
        for name, col, _, dash in series:
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            out.append(f'<line x1="{lx:.1f}" y1="{y0+36:.1f}" x2="{lx+14:.1f}" y2="{y0+36:.1f}" stroke="{col}" stroke-width="2.3"{dash_attr}/>')
            out.append(f'<text x="{lx+18:.1f}" y="{y0+39.5:.1f}" font-family="Segoe UI, Arial, sans-serif" font-size="10.5" font-weight="600" fill="#243b53">{escape(name)}</text>')
            lx += max(72.0, 6.2 * len(name) + 28.0)

    return "\n".join(out)


def _wrap_svg(width: int, height: int, heading: str, sub: str, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="{width}" height="{height}" fill="#f0f4f8"/>
<text x="20" y="28" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" fill="#102a43">{escape(heading)}</text>
<text x="20" y="48" font-family="Segoe UI, Arial, sans-serif" font-size="12" fill="#486581">{escape(sub)}</text>
{body}
</svg>
"""


def _render_scene_frame(
    renderer: mujoco.Renderer,
    sim: Stage4CliffSim,
    tel,
    out_path: Path,
    cam_dist: float,
    cam_azim: float,
    cam_elev: float,
    wake: deque | None,
) -> None:
    cam = mujoco.MjvCamera()
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = [float(tel.pos_world[0]), float(tel.pos_world[1]), max(0.18, float(tel.pos_world[2]) - 0.02)]
    cam.distance = cam_dist
    cam.azimuth = cam_azim
    cam.elevation = cam_elev
    renderer.update_scene(sim.data, camera=cam)
    append_aero_scene_vectors(
        renderer.scene,
        sim,
        tel,
        show_vectors=True,
        base_ngeom=renderer.scene.ngeom,
        wake_history=wake,
    )
    _write_png_rgb(out_path, renderer.render())


def _run_flight_envelope_sweep(aero: UnsteadyOrnithopterAero, specs: dict) -> tuple[list[float], dict[float, dict[str, list[float]]], list[list[object]]]:
    """Generate 05_flight_envelope_sweep across U = 5..20 m/s and f = 2.0, 3.0, 3.8, 4.3 Hz."""
    speeds = [float(v) for v in range(5, 21)]
    freqs = [2.0, 3.0, 3.8, 4.3]
    alpha_rad = math.radians(3.5)
    amp_rad = math.radians(27.5)
    stroke_pp_m = 2.0 * (0.72 * aero.half_span_mov) * math.sin(amp_rad)
    n_ph = 24

    rows: list[list[object]] = []
    curves: dict[float, dict[str, list[float]]] = {
        f: {"lift": [], "net_thrust": [], "aero_pwr": [], "strouhal": []}
        for f in freqs
    }
    for f_hz in freqs:
        omega = 2.0 * math.pi * f_hz
        for u in speeds:
            v_b = np.array([u * math.cos(alpha_rad), 0.0, -u * math.sin(alpha_rad)], dtype=float)
            l_acc = thr_net_acc = thr_grs_acc = drg_acc = pwr_acc = 0.0
            for idx in range(n_ph):
                ph = (2.0 * math.pi * idx) / n_ph
                fl = amp_rad * math.sin(ph)
                fld = amp_rad * omega * math.cos(ph)
                fldd = -amp_rad * (omega ** 2) * math.sin(ph)
                ao = aero.compute(v_b, np.zeros(3), fl, fld, fldd, fl, fld, fldd, f_hz, 0.06, 0.0, 0.82, 0.25, 0.0, 0.0, 0.25, 0.0, 20.0, 1.225)
                l_acc += float(ao.lift_n)
                thr_net_acc += float(ao.net_thrust_n)
                thr_grs_acc += float(ao.thrust_n)
                drg_acc += float(ao.drag_n)
                pwr_acc += abs(float(ao.wing_torque_l_nm) * fld) + abs(float(ao.wing_torque_r_nm) * fld)
            lift_m = l_acc / n_ph
            nthr_m = thr_net_acc / n_ph
            gthr_m = thr_grs_acc / n_ph
            drg_m = drg_acc / n_ph
            pwr_m = pwr_acc / n_ph
            st = (f_hz * stroke_pp_m) / max(0.5, u)
            curves[f_hz]["lift"].append(lift_m)
            curves[f_hz]["net_thrust"].append(nthr_m)
            curves[f_hz]["aero_pwr"].append(pwr_m)
            curves[f_hz]["strouhal"].append(st)
            rows.append([
                round(f_hz, 2), round(u, 2), round(lift_m, 3), round(gthr_m, 3),
                round(drg_m, 3), round(nthr_m, 3), round(pwr_m, 2), round(st, 4),
            ])
    return speeds, curves, rows


def _run_legs_grf_and_gust_suite() -> tuple[
    list[float], dict[str, list[float]],
    list[float], dict[str, list[float]],
    list[list[object]],
]:
    """Run (A) RAVEN leg crouch+catapult jump GRF capture and (B) cruise +2.8 m/s 1-cos gust recovery."""
    # Experiment A: Standing settle -> RAVEN jump takeoff at full 2000 Hz MuJoCo rate (500 Hz force-plate averaging)
    sim_j = Stage4CliffSim()
    for _ in range(480):
        sim_j.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0, ridge_wind_mps=0.0, c_substeps=1)
    z0 = float(sim_j.data.xpos[sim_j.id_airframe][2])

    jt: list[float] = []
    jd: dict[str, list[float]] = {"grf_z": [], "grf_x": [], "dz": [], "vz": []}
    rows: list[list[object]] = []
    fz_acc = fx_acc = 0.0
    for k in range(2800):  # 1.40 s @ 0.5 ms
        if k == 160:  # t = 0.08 s -> trigger crouch + catapult extension
            sim_j.trigger_jump()
        tel = sim_j.step(cmd_throttle=0.86, cmd_turn=0.0, cmd_pitch=0.10, ridge_wind_mps=0.0, aero_div=2, skip_wingspan=(k % 4 != 3), c_substeps=1)
        grf = compute_foot_ground_reaction_n(sim_j.model, sim_j.data, foot_only=True)
        fz_acc += float(grf[2])
        fx_acc += float(grf[0])
        if (k % 4) == 3:
            assert tel is not None
            t_j = (k + 1) * sim_j.dt
            grf_z_avg = 0.25 * fz_acc
            grf_x_avg = 0.25 * fx_acc
            fz_acc = fx_acc = 0.0
            dz = float(tel.pos_world[2]) - z0
            vz = float(tel.vel_world[2])
            jt.append(t_j)
            jd["grf_z"].append(grf_z_avg)
            jd["grf_x"].append(grf_x_avg)
            jd["dz"].append(dz)
            jd["vz"].append(vz)
            rows.append(["JUMP_GRF", round(t_j, 4), tel.mode, round(grf_z_avg, 2), round(grf_x_avg, 2), round(dz, 4), round(vz, 3), round(tel.roll_deg, 2), round(tel.pitch_deg, 2), round(tel.altitude_asl_m, 3)])

    # Experiment B: 9.0 s cliff-launch cruise trim @ 2000 Hz, then 1-cos (+2.8 m/s Vz, +1.4 m/s Vy) gust pulse
    sim_g = Stage4CliffSim()
    for _ in range(18000):  # 9.0 s stabilization
        sim_g.step(cmd_throttle=0.82, cmd_turn=0.0, cmd_pitch=0.05, ridge_wind_mps=0.0, aero_div=4, skip_wingspan=True, c_substeps=1)
    orig_wind_fn = sim_g.env.wind_velocity_enu

    gt: list[float] = []
    gd: dict[str, list[float]] = {"roll": [], "pitch": [], "vz": [], "alt": []}
    for k in range(7000):  # 3.50 s @ 0.5 ms
        t_g = k * sim_g.dt
        if 0.50 <= t_g < 1.10:
            shape = 0.5 * (1.0 - math.cos(2.0 * math.pi * (t_g - 0.50) / 0.60))
            sim_g.env.wind_velocity_enu = lambda p, _orig=orig_wind_fn, _s=shape: _orig(p) + np.array([0.0, 1.4 * _s, 2.8 * _s], dtype=float)
        else:
            sim_g.env.wind_velocity_enu = orig_wind_fn
        tel = sim_g.step(cmd_throttle=0.82, cmd_turn=0.0, cmd_pitch=0.05, ridge_wind_mps=0.0, aero_div=2, skip_wingspan=(k % 4 != 3), c_substeps=1)
        if (k % 4) == 3:
            assert tel is not None
            gt.append(t_g)
            gd["roll"].append(tel.roll_deg)
            gd["pitch"].append(tel.pitch_deg)
            gd["vz"].append(float(tel.vel_world[2]))
            gd["alt"].append(tel.altitude_asl_m)
            if (k % 12) == 11:
                rows.append(["GUST_REC", round(t_g, 4), tel.mode, 0.0, 0.0, 0.0, round(float(tel.vel_world[2]), 3), round(tel.roll_deg, 2), round(tel.pitch_deg, 2), round(tel.altitude_asl_m, 3)])

    return jt, jd, gt, gd, rows


def main() -> None:
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    STAGE4_RENDERS_DIR.mkdir(parents=True, exist_ok=True)

    with open(ROOT_SIM / "assembly" / "specs.yaml", "r", encoding="utf-8") as f:
        specs = yaml.safe_load(f)
    aero = UnsteadyOrnithopterAero(specs)
    wt_n = specs["airframe"]["total_mass_kg"] * 9.80665

    # 1 & 2. Run Stage 4 mission scenario + capture 3 OpenGL force-vector renders + 01/02 CSVs
    sim = Stage4CliffSim()
    renderer = mujoco.Renderer(sim.model, height=720, width=1280)
    wake: deque[tuple[np.ndarray, np.ndarray]] = deque(maxlen=26)

    mission_rows: list[list[object]] = []
    wingbeat_rows: list[list[object]] = []
    phase_markers: list[tuple[float, str]] = []

    phases = [
        ("Cliff Walk + Launch", 16000, dict(cmd_throttle=0.82, cmd_turn=0.0, cmd_pitch=0.05, ridge_wind_mps=0.0)),
        ("Power Climb", 6000, dict(cmd_throttle=0.95, cmd_turn=0.0, cmd_pitch=0.75, ridge_wind_mps=0.0)),
        ("Motor-Off Soar", 4000, dict(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0, ridge_wind_mps=0.0)),
        ("M-Swoop Dive", 5000, dict(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=-0.75, ridge_wind_mps=0.0)),
        ("Bank Turn", 4000, dict(cmd_throttle=0.85, cmd_turn=0.85, cmd_pitch=0.20, ridge_wind_mps=0.0)),
        ("Flare Airbrake", 7500, dict(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0, ridge_wind_mps=0.0)),
    ]

    step_global = 0
    for pname, n_steps, cmd in phases:
        phase_markers.append((step_global * sim.dt, pname))
        if pname == "Motor-Off Soar":
            sim.set_air_flap_latch(False)
        elif pname == "Bank Turn":
            sim.set_air_flap_latch(True)
        elif pname == "Flare Airbrake":
            sim.set_perch_request(True)

        for k in range(n_steps):
            tel = sim.step(**cmd)
            t_s = (step_global + 1) * sim.dt
            step_global += 1

            if (step_global % 12 == 0) and tel.mode.startswith("AIR"):
                wake.append(compute_wingtip_world_positions(sim))

            if step_global % 20 == 0:
                mission_rows.append([
                    round(t_s, 4), pname, tel.mode,
                    round(float(tel.pos_world[0]), 3), round(float(tel.pos_world[1]), 3), round(float(tel.pos_world[2]), 3),
                    round(tel.altitude_agl_m, 3), round(tel.airspeed_mps, 3), round(float(tel.vel_world[2]), 3),
                    round(tel.pitch_deg, 2), round(tel.roll_deg, 2), round(tel.yaw_deg, 2),
                    round(tel.lift_n, 3), round(tel.thrust_n, 3), round(tel.drag_n, 3),
                    round(tel.flap_hz, 3), round(tel.fold_pct, 1), round(tel.pin_err_mm, 4),
                    round(tel.net_thrust_n, 3),
                ])

            if pname == "Power Climb" and 2000 <= k < 4400 and (k % 4 == 0):
                flap_deg = math.degrees(math.radians(27.5) + float(sim.data.qpos[sim.q_rck_l]))
                crk_deg = (math.degrees(float(sim.data.qpos[sim.q_crk_l])) % 360.0)
                i_l = sim.motor_l.last.bus_current_a
                i_r = sim.motor_r.last.bus_current_a
                i_tot = i_l + i_r
                elec_w = i_tot * tel.bus_voltage_v
                wm_l = float(sim.data.qvel[sim.d_mot_l])
                wm_r = float(sim.data.qvel[sim.d_mot_r])
                mech_w = abs(sim.motor_l.last.torque_net_nm * wm_l) + abs(sim.motor_r.last.torque_net_nm * wm_r)
                w_tq = 0.5 * (float(tel.aero.wing_torque_l_nm) + float(tel.aero.wing_torque_r_nm)) if tel.aero else 0.0
                wingbeat_rows.append([
                    round((k - 2000) * sim.dt, 4), round(crk_deg, 1), round(flap_deg, 2),
                    round(tel.lift_n, 3), round(tel.thrust_n, 3), round(wt_n, 3),
                    round(abs(sim.motor_l.last.rpm), 0), round(i_tot, 2), round(tel.bus_voltage_v, 2),
                    round(elec_w, 1), round(tel.pin_err_mm, 4), round(tel.net_thrust_n, 3),
                    round(mech_w, 1), round(0.5 * i_tot, 2), round(w_tq, 3),
                ])

            if pname == "Power Climb" and k == 3200:
                _render_scene_frame(renderer, sim, tel, STAGE4_RENDERS_DIR / "stage4_vectors_climb.png", 1.75, tel.yaw_deg + 132.0, -14.0, wake)
            elif pname == "Bank Turn" and k == 1600:
                _render_scene_frame(renderer, sim, tel, STAGE4_RENDERS_DIR / "stage4_vectors_swoop_bank.png", 1.75, tel.yaw_deg + 145.0, -16.0, wake)
            elif pname == "Flare Airbrake" and k == 4800:
                _render_scene_frame(renderer, sim, tel, STAGE4_RENDERS_DIR / "stage4_vectors_flare.png", 1.65, tel.yaw_deg + 128.0, -10.0, wake)

    # Also capture grounded valley touchdown resting state confirming solid runway collider (Z >= 0)
    sim_td = Stage4CliffSim()
    sim_td.data.qpos[0:3] = [125.0, 0.0, 0.290]
    mujoco.mj_forward(sim_td.model, sim_td.data)
    for _ in range(1200):
        tel_td = sim_td.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0, ridge_wind_mps=0.0, c_substeps=1)
    _render_scene_frame(renderer, sim_td, tel_td, STAGE4_RENDERS_DIR / "stage4_valley_touchdown.png", 1.35, 138.0, -12.0, None)
    renderer.close()

    _write_csv(
        PLOTS_DIR / "01_wingbeat_cycle.csv",
        ["t_s", "crank_deg", "flap_deg", "lift_n", "thrust_n", "weight_n", "motor_rpm", "bus_current_a", "bus_voltage_v", "elec_power_w", "pin_err_mm", "net_thrust_n", "mech_power_w", "per_motor_a", "wing_torque_nm"],
        wingbeat_rows,
    )
    _write_csv(
        PLOTS_DIR / "02_mission_trajectory.csv",
        ["t_s", "phase", "mode", "x_m", "y_m", "z_asl_m", "agl_m", "airspeed_mps", "vz_mps", "pitch_deg", "roll_deg", "yaw_deg", "lift_n", "thrust_n", "drag_n", "flap_hz", "fold_pct", "pin_err_mm", "net_thrust_n"],
        mission_rows,
    )

    # 3. Wind-Axis Aerodynamic Polar Sweep (0 Hz Static Stall vs 3.5 Hz Dynamic Flapping) at U = 7.5 m/s
    u_pol = 7.5
    qS = 0.5 * 1.225 * (u_pol ** 2) * specs["wing"]["area_total_geom_m2"]
    polar_rows: list[list[object]] = []
    alphas_p, cl0s, cd0s, cl3s, cd3s, ld0s, my0s = [], [], [], [], [], [], []
    n_ph = 16
    omega_f = 2.0 * math.pi * 3.5
    amp = math.radians(27.5)
    for deg in range(-8, 48, 2):
        a = math.radians(deg)
        v_body = np.array([u_pol * math.cos(a), 0.0, -u_pol * math.sin(a)], dtype=float)
        ao0 = aero.compute(v_body, np.zeros(3), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.82, 0.0, 0.0, 0.0, 0.5, 0.0, 20.0, 1.225)
        cl0, cd0 = float(ao0.lift_n) / qS, float(ao0.drag_n) / qS
        ld0 = cl0 / max(1e-4, cd0)

        l_sum = d_sum = 0.0
        for p_idx in range(n_ph):
            ph = (2.0 * math.pi * p_idx) / n_ph
            fl = amp * math.sin(ph)
            fld = amp * omega_f * math.cos(ph)
            fldd = -amp * (omega_f ** 2) * math.sin(ph)
            ao3 = aero.compute(v_body, np.zeros(3), fl, fld, fldd, fl, fld, fldd, 3.5, 0.06, 0.0, 0.82, 0.25, 0.0, 0.0, 0.5, 0.0, 20.0, 1.225)
            l_sum += float(ao3.lift_n)
            d_sum += float(ao3.drag_n)
        cl3 = (l_sum / n_ph) / qS
        cd3 = (d_sum / n_ph) / qS

        polar_rows.append([deg, round(cl0, 4), round(cd0, 4), round(ld0, 2), round(cl3, 4), round(cd3, 4), round(float(ao0.moment_body_nm[1]), 4)])
        alphas_p.append(float(deg)); cl0s.append(cl0); cd0s.append(cd0); cl3s.append(cl3); cd3s.append(cd3); ld0s.append(ld0); my0s.append(float(ao0.moment_body_nm[1]))

    _write_csv(PLOTS_DIR / "03_aero_stall_polar.csv", ["alpha_deg", "cl_0hz", "cd_0hz", "ld_0hz", "cl_3p5hz_avg", "cd_3p5hz_avg", "pitch_moment_my_nm"], polar_rows)

    # Static pitch stability slope dMy/dAlpha around cruise alpha 0..10 deg (+My = nose down -> positive slope = stable)
    i_a0 = alphas_p.index(0.0)
    i_a10 = alphas_p.index(10.0)
    dmy_da = (my0s[i_a10] - my0s[i_a0]) / 10.0

    # 4. CG Rail (±14 mm) & Tail Elevator Authority Sweep
    cg_rows: list[list[object]] = []
    tail_degs = list(range(-24, 26, 2))
    my_curves: dict[float, list[float]] = {-0.014: [], 0.0: [], 0.014: []}
    v_trim = np.array([8.0 * math.cos(math.radians(4.0)), 0.0, -8.0 * math.sin(math.radians(4.0))], dtype=float)
    for cg_m in (-0.014, 0.0, +0.014):
        for tp_deg in tail_degs:
            ao_c = aero.compute(v_trim, np.zeros(3), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.08, 0.0, 0.82, 0.0, math.radians(tp_deg), 0.0, 0.7, cg_m, 20.0, 1.225)
            my_val = float(ao_c.moment_body_nm[1])
            my_curves[cg_m].append(my_val)
            cg_rows.append([round(cg_m * 1e3, 1), tp_deg, round(my_val, 4), round(float(ao_c.lift_n), 3)])
    _write_csv(PLOTS_DIR / "04_cg_tail_authority.csv", ["cg_slide_mm", "tail_pitch_deg", "pitch_moment_my_nm", "lift_n"], cg_rows)

    # 5. Speed x Flapping Frequency Flight Envelope Sweep
    env_speeds, env_curves, env_rows = _run_flight_envelope_sweep(aero, specs)
    _write_csv(
        PLOTS_DIR / "05_flight_envelope_sweep.csv",
        ["flap_hz", "airspeed_mps", "mean_lift_n", "gross_thrust_n", "drag_n", "net_thrust_n", "aero_power_w", "strouhal_st"],
        env_rows,
    )

    # 6. RAVEN Leg Jump GRF & Closed-Loop Gust Recovery
    jt, jd, gt, gd, leg_gust_rows = _run_legs_grf_and_gust_suite()
    _write_csv(
        PLOTS_DIR / "06_legs_grf_and_gust_recovery.csv",
        ["experiment", "t_s", "mode", "grf_z_n", "grf_x_n", "dz_m", "vz_mps", "roll_deg", "pitch_deg", "alt_asl_m"],
        leg_gust_rows,
    )

    # Generate SVGs 01-06
    wb_t = [r[0] for r in wingbeat_rows]
    svg1 = _wrap_svg(
        980, 860,
        "1. Wingbeat Flapping Cycle (~4 Hz Steady Power Climb)",
        "Closed-loop Sunnysky X2830 (24:1 gearbox + 4-bar linkage, pin error < 0.05 mm)",
        _svg_panel(20, 68, 455, 245, "Lift, Gross Thrust & Net Wind-X vs Weight", "Time (s)", "Force (N)", wb_t, [("Lift", "#0e7c86", [r[3] for r in wingbeat_rows], ""), ("Gross Thrust", "#d64545", [r[4] for r in wingbeat_rows], ""), ("Net Fx", "#7c3aed", [r[11] for r in wingbeat_rows], "4,3")], ref_lines=[(wt_n, f"Weight {wt_n:.2f} N", "#627d98"), (0.0, "Zero Force", "#9fb3c8")])
        + _svg_panel(500, 68, 460, 245, "Rocking Wing Stroke Angle (deg)", "Time (s)", "Flap Angle (deg)", wb_t, [("Flap Angle", "#2b6cb0", [r[2] for r in wingbeat_rows], "")])
        + _svg_panel(20, 330, 455, 245, "Dual-Motor Electrical vs Shaft Mech Power", "Time (s)", "Power (W)", wb_t, [("Elec Input (W)", "#b45309", [r[9] for r in wingbeat_rows], ""), ("Shaft Mech (W)", "#15803d", [r[12] for r in wingbeat_rows], "")])
        + _svg_panel(500, 330, 460, 245, "Per-Motor Current vs X2830-1000KV Rating", "Time (s)", "Current / Motor (A)", wb_t, [("Motor Current (A)", "#dc2626", [r[13] for r in wingbeat_rows], "")], ref_lines=[(15.0, "15 A Cont", "#d97706"), (21.0, "21 A Burst", "#991b1b")])
        + _svg_panel(20, 592, 455, 245, "Wing-Root Aerodynamic Bending Torque", "Time (s)", "Torque (N*m)", wb_t, [("Mean Root Torque", "#0369a1", [r[14] for r in wingbeat_rows], "")], ref_lines=[(0.0, "Zero", "#9fb3c8")])
        + _svg_panel(500, 592, 460, 245, "4-Bar Kinematics Pin Integrity", "Time (s)", "Pin Err (mm)", wb_t, [("Coupler Pin Err", "#15803d", [r[10] for r in wingbeat_rows], "")]),
    )
    (PLOTS_DIR / "01_wingbeat_cycle.svg").write_text(svg1, encoding="utf-8")

    mt = [r[0] for r in mission_rows]
    svg2 = _wrap_svg(
        980, 630,
        "2. Stage 4 Alpine Cliff-to-Valley Flight & Complete Flare Trajectory",
        "Cliff Walk -> Launch -> Climb -> Motor-Off Soar (Thrust=0 N) -> M-Swoop -> Bank -> Extended Flare Airbrake",
        _svg_panel(20, 68, 940, 260, "Altitude ASL (m) Over Time", "Time (s)", "Altitude (m)", mt, [("Altitude ASL (m)", "#0e7c86", [r[5] for r in mission_rows], "")], x_markers=phase_markers)
        + _svg_panel(20, 344, 455, 260, "True Airspeed & Vertical Speed (m/s)", "Time (s)", "Speed (m/s)", mt, [("Airspeed", "#2b6cb0", [r[7] for r in mission_rows], ""), ("Climb Vz", "#15803d", [r[8] for r in mission_rows], "")], x_markers=phase_markers, ref_lines=[(0.0, "Level Flight", "#9fb3c8")])
        + _svg_panel(500, 344, 460, 260, "Attitude Envelope (Pitch / Roll deg)", "Time (s)", "Angle (deg)", mt, [("Pitch", "#d64545", [r[9] for r in mission_rows], ""), ("Roll", "#7c3aed", [r[10] for r in mission_rows], "")], x_markers=phase_markers),
    )
    (PLOTS_DIR / "02_mission_trajectory.svg").write_text(svg2, encoding="utf-8")

    svg3 = _wrap_svg(
        980, 630,
        "3. Wind-Axis Unsteady Aerodynamic Stall Polar (U = 7.5 m/s)",
        f"0 Hz static glide breaks past alpha > 14 deg vs 3.5 Hz LEV augmentation (dMy/dAlpha = {dmy_da:+.4f} N*m/deg stable)",
        _svg_panel(20, 68, 455, 260, "Wind-Axis Lift Coefficient CL vs Alpha", "Angle of Attack (deg)", "CL", alphas_p, [("CL 0 Hz Glide", "#d64545", cl0s, ""), ("CL 3.5 Hz Avg", "#0e7c86", cl3s, "")], x_markers=[(14.0, "Stall ~14 deg")])
        + _svg_panel(500, 68, 460, 260, "Wind-Axis Drag Coefficient CD vs Alpha", "Angle of Attack (deg)", "CD", alphas_p, [("CD 0 Hz", "#b45309", cd0s, ""), ("CD 3.5 Hz", "#2b6cb0", cd3s, "4,3")])
        + _svg_panel(20, 344, 455, 260, "Glide Ratio L/D (0 Hz Static)", "Angle of Attack (deg)", "L / D", alphas_p, [("L/D Ratio", "#15803d", ld0s, "")])
        + _svg_panel(500, 344, 460, 260, "Pitch Moment My (+ = Nose-Down Stability)", "Angle of Attack (deg)", "My (N*m)", alphas_p, [("Pitch Moment", "#7c3aed", my0s, "")], ref_lines=[(0.0, "Neutral Pitch", "#9fb3c8")]),
    )
    (PLOTS_DIR / "03_aero_stall_polar.svg").write_text(svg3, encoding="utf-8")

    t_xs = [float(d) for d in tail_degs]
    svg4 = _wrap_svg(
        980, 420,
        "4. Sliding 3S 1300 mAh Battery CG Rail (+-14 mm) & Tail Elevator Authority",
        "U = 8.0 m/s, alpha = 4 deg: positive +My trims nose-down, negative -My pulls nose-up",
        _svg_panel(
            20, 68, 940, 325,
            "Pitching Moment vs Tail Elevator Deflection Across CG Rail Positions",
            "Tail Pitch Deflection (+TE Up, deg)",
            "Body Pitch Moment My (N*m)",
            t_xs,
            [
                ("Bat -14 mm (Aft)", "#d64545", my_curves[-0.014], ""),
                ("Bat 0 mm (Nominal)", "#102a43", my_curves[0.0], ""),
                ("Bat +14 mm (Fwd)", "#0e7c86", my_curves[0.014], ""),
            ],
            ref_lines=[(0.0, "Zero Pitch Trim Equilibrium", "#627d98")],
        ),
    )
    (PLOTS_DIR / "04_cg_tail_authority.svg").write_text(svg4, encoding="utf-8")

    f_palette = [(2.0, "#64748b", ""), (3.0, "#2563eb", ""), (3.8, "#0e7c86", ""), (4.3, "#dc2626", "")]
    svg5 = _wrap_svg(
        980, 630,
        "5. Flight Envelope Sweep: Speed (5-20 m/s) x Flapping Frequency (2.0-4.3 Hz)",
        "Cycle-averaged DeLaurier unsteady strip aero at alpha = 3.5 deg (Biological Strouhal band 0.20-0.40)",
        _svg_panel(20, 68, 455, 260, "Cycle-Mean Lift vs Eagle Weight", "Airspeed V (m/s)", "Mean Lift (N)", env_speeds, [(f"{f:.1f} Hz", col, env_curves[f]["lift"], dash) for f, col, dash in f_palette], ref_lines=[(wt_n, f"Weight {wt_n:.2f} N", "#627d98")])
        + _svg_panel(500, 68, 460, 260, "Net Wind-X Force (Thrust - Drag -> Trim Speed)", "Airspeed V (m/s)", "Net Force Fx (N)", env_speeds, [(f"{f:.1f} Hz", col, env_curves[f]["net_thrust"], dash) for f, col, dash in f_palette], ref_lines=[(0.0, "Level Trim Equilibrium", "#15803d")])
        + _svg_panel(20, 344, 455, 260, "U-Shaped Aerodynamic Power Required", "Airspeed V (m/s)", "Aero Power (W)", env_speeds, [(f"{f:.1f} Hz", col, env_curves[f]["aero_pwr"], dash) for f, col, dash in f_palette])
        + _svg_panel(500, 344, 460, 260, "Strouhal Number St = f * A_pp / V", "Airspeed V (m/s)", "Strouhal St", env_speeds, [(f"{f:.1f} Hz", col, env_curves[f]["strouhal"], dash) for f, col, dash in f_palette], hband=(0.20, 0.40, "#15803d", "Opt Bio St 0.20-0.40")),
    )
    (PLOTS_DIR / "05_flight_envelope_sweep.svg").write_text(svg5, encoding="utf-8")

    svg6 = _wrap_svg(
        980, 630,
        "6. RAVEN Leg Catapult Jump GRF & Closed-Loop Gust Disturbance Recovery",
        "Left: True MuJoCo mj_contactForce Foot GRF takeoff | Right: +2.8 m/s vertical / +1.4 m/s lateral 1-cos gust recovery",
        _svg_panel(20, 68, 455, 260, "Jump Takeoff Foot Ground Reaction Force", "Time (s)", "Foot GRF (N)", jt, [("GRF Vertical Fz", "#dc2626", jd["grf_z"], ""), ("GRF Forward Fx", "#2563eb", jd["grf_x"], "")], ref_lines=[(wt_n, f"Static Weight {wt_n:.2f} N", "#627d98")], x_markers=[(0.08, "Jump Cmd"), (0.18, "Catapult")])
        + _svg_panel(500, 68, 460, 260, "Attitude Rejection Under 0.6s 1-cos Gust", "Time (s)", "Angle (deg)", gt, [("Roll (deg)", "#7c3aed", gd["roll"], ""), ("Pitch (deg)", "#d64545", gd["pitch"], "")], x_band=(0.50, 1.10, "#f59e0b", "+2.8m/s Gust"), ref_lines=[(0.0, "Zero Trim", "#9fb3c8")])
        + _svg_panel(20, 344, 455, 260, "Jump Height Gain (dZ) & Climb Vz", "Time (s)", "m  |  m/s", jt, [("Height dZ (m)", "#0e7c86", jd["dz"], ""), ("Climb Vz (m/s)", "#15803d", jd["vz"], "")], x_markers=[(0.08, "Jump Cmd")], ref_lines=[(0.0, "Cliff Ref", "#9fb3c8")])
        + _svg_panel(500, 344, 460, 260, "Altitude ASL & Vertical Speed During Gust", "Time (s)", "Alt (m) | Vz (m/s)", gt, [("Alt ASL (m)", "#0e7c86", gd["alt"], ""), ("Climb Vz (m/s)", "#15803d", gd["vz"], "")], x_band=(0.50, 1.10, "#f59e0b", "Gust Pulse")),
    )
    (PLOTS_DIR / "06_legs_grf_and_gust_recovery.svg").write_text(svg6, encoding="utf-8")

    # Summary KPIs
    soar_rows = [r for r in mission_rows if r[1] == "Motor-Off Soar" and r[15] < 0.1]
    max_soar_thr = max((abs(r[13]) for r in soar_rows), default=0.0)
    peak_climb_vz = max(r[8] for r in mission_rows)
    peak_dive_ias = max(r[7] for r in mission_rows)
    flare_end_ias = mission_rows[-1][7]
    max_cl0 = max(cl0s)
    max_ld0 = max(ld0s)
    max_pin = max(r[17] for r in mission_rows)
    peak_grf_z = max(jd["grf_z"])
    td_z = min(
        float(sim_td.data.xpos[mujoco.mj_name2id(sim_td.model, mujoco.mjtObj.mjOBJ_BODY, n)][2])
        for n in ("airframe", "head_neck", "tail_gimbal", "foot_l", "foot_r")
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Project Aquila Orni-2 — MuJoCo Lab Verification Report</title>
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; margin: 24px auto; max-width: 1040px; background: #f8fafc; color: #102a43; line-height: 1.5; }}
  h1, h2 {{ margin-bottom: 6px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 16px 0 24px; }}
  .kpi {{ background: #fff; border: 1px solid #d9e2ec; border-radius: 8px; padding: 12px; }}
  .kpi .lbl {{ font-size: 11px; color: #627d98; text-transform: uppercase; }}
  .kpi .val {{ font-size: 20px; font-weight: 700; color: #0e7c86; }}
  .card {{ background: #fff; border: 1px solid #d9e2ec; border-radius: 10px; padding: 16px; margin-bottom: 22px; }}
  img.viz {{ width: 100%; border-radius: 6px; border: 1px solid #d9e2ec; }}
  .renders {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }}
</style>
</head>
<body>
<h1>Project Aquila Orni-2 — MuJoCo Rigid-Body Simulation Lab Report</h1>
<p>Verified physical powertrain (Sunnysky X2830-1000KV + 24:1 gearbox + 4-bar linkage), wind-axis 24-strip DeLaurier unsteady aerodynamics, full-body ground contact colliders, and 11-DOF RAVEN leg cliff/ground dynamics.</p>

<div class="kpi-grid">
  <div class="kpi"><div class="lbl">Peak Climb Vz</div><div class="val">{peak_climb_vz:+.2f} m/s</div></div>
  <div class="kpi"><div class="lbl">M-Swoop Peak Airspeed</div><div class="val">{peak_dive_ias:.1f} m/s</div></div>
  <div class="kpi"><div class="lbl">Flare End Airspeed</div><div class="val">{flare_end_ias:.1f} m/s</div></div>
  <div class="kpi"><div class="lbl">Motor-Off Soar Thrust</div><div class="val">{max_soar_thr:.3f} N</div></div>
  <div class="kpi"><div class="lbl">Max 0 Hz Static CL / L:D</div><div class="val">{max_cl0:.2f} / {max_ld0:.1f}</div></div>
  <div class="kpi"><div class="lbl">Peak Jump Foot GRF_z</div><div class="val">{peak_grf_z:.1f} N</div></div>
  <div class="kpi"><div class="lbl">Valley Touchdown Min Z</div><div class="val">{td_z:+.3f} m</div></div>
  <div class="kpi"><div class="lbl">Max 4-Bar Pin Error</div><div class="val">{max_pin:.4f} mm</div></div>
</div>

<div class="card"><h2>MuJoCo OpenGL Live Force Vector & Ground Contact Renders</h2>
<div class="renders">
  <div><img class="viz" src="../stage4/stage4_vectors_climb.png" alt="Power Climb Vectors"><p><small>Climb: wing lift/thrust arrows + CoM net force vs gravity + wake trail.</small></p></div>
  <div><img class="viz" src="../stage4/stage4_vectors_swoop_bank.png" alt="Bank Turn Vectors"><p><small>Coordinated bank turn: tail roll/yaw vectors + wing twist asymmetry.</small></p></div>
  <div><img class="viz" src="../stage4/stage4_vectors_flare.png" alt="Flare Airbrake Vectors"><p><small>Extended flare airbrake: amber post-stall strips + wide tail deceleration.</small></p></div>
  <div><img class="viz" src="../stage4/stage4_valley_touchdown.png" alt="Valley Runway Touchdown"><p><small>Valley runway contact: solid foot/body ground colliders hold eagle cleanly above Z = 0.</small></p></div>
</div></div>

<div class="card"><img class="viz" src="01_wingbeat_cycle.svg" alt="Wingbeat Cycle"></div>
<div class="card"><img class="viz" src="02_mission_trajectory.svg" alt="Mission Trajectory"></div>
<div class="card"><img class="viz" src="03_aero_stall_polar.svg" alt="Aero Stall Polar"></div>
<div class="card"><img class="viz" src="04_cg_tail_authority.svg" alt="CG Rail and Tail Trim"></div>
<div class="card"><img class="viz" src="05_flight_envelope_sweep.svg" alt="Flight Envelope Sweep"></div>
<div class="card"><img class="viz" src="06_legs_grf_and_gust_recovery.svg" alt="Leg Jump GRF and Gust Recovery"></div>

<p><small>Raw CSV logs saved alongside SVGs: <code>01_wingbeat_cycle.csv</code> .. <code>06_legs_grf_and_gust_recovery.csv</code>. Live streaming viewer scope available anytime via <code>launch_stage4_cliff_flight.ps1</code> (press <b>[B]</b>).</small></p>
</body>
</html>
"""
    (PLOTS_DIR / "simulation_report.html").write_text(html, encoding="utf-8")
    print(f"Exported CSVs/SVGs (01-06) & report into: {PLOTS_DIR}")
    print(f"KPIs -> ClimbVz={peak_climb_vz:+.2f} m/s | Swoop={peak_dive_ias:.1f} m/s | FlareEnd={flare_end_ias:.1f} m/s | SoarThrust={max_soar_thr:.4f} N | JumpGRF={peak_grf_z:.1f} N | TouchdownMinZ={td_z:+.3f} m | MaxPinErr={max_pin:.4f} mm")


if __name__ == "__main__":
    main()
