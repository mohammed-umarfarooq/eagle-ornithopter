"""Unit tests for wind-axis aero metrics, full-body ground colliders, real Foot GRF, step_frame, and LiveTelemetryScope."""

from __future__ import annotations

import math
from pathlib import Path
import urllib.request

import mujoco
import numpy as np
import yaml

from aquila_sim_v2.assembly.physics.stage4_cliff_sim import Stage4CliffSim
from aquila_sim_v2.assembly.viewers.aero_overlay import compute_foot_ground_reaction_n
from aquila_sim_v2.assembly.viewers.live_scope import LiveTelemetryScope
from aquila_sim_v2.core.aerodynamics import UnsteadyOrnithopterAero

SPEC_PATH = Path(__file__).resolve().parents[1] / "assembly" / "specs.yaml"


def test_wind_axis_soar_zero_thrust_and_active_flap_propulsion() -> None:
    specs = yaml.safe_load(SPEC_PATH.read_text(encoding="utf-8"))
    aero = UnsteadyOrnithopterAero(specs)
    a = math.radians(6.0)
    u = 9.0
    v_body = np.array([u * math.cos(a), 0.0, -u * math.sin(a)], dtype=float)

    ao_soar = aero.compute(v_body, np.zeros(3), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.08, 0.0, 0.82, 0.0, 0.0, 0.0, 0.3, 0.0, 20.0, 1.225)
    assert ao_soar.thrust_n == 0.0
    assert ao_soar.drag_n > 0.20
    assert math.isclose(ao_soar.net_thrust_n, -ao_soar.drag_n, rel_tol=1e-6, abs_tol=1e-6)
    assert ao_soar.lift_n > 2.0

    # Active downstroke flapping generates strictly positive gross propulsive thrust
    w_f = 2.0 * math.pi * 3.5
    amp = math.radians(27.5)
    ao_flap = aero.compute(v_body, np.zeros(3), 0.0, -amp * w_f, 0.0, 0.0, -amp * w_f, 0.0, 3.5, 0.06, 0.0, 0.82, 0.25, 0.0, 0.0, 0.25, 0.0, 20.0, 1.225)
    assert ao_flap.thrust_n > 0.20
    assert ao_flap.drag_n > 0.0


def test_full_body_ground_colliders_prevent_underground_sink() -> None:
    sim = Stage4CliffSim()
    sim.data.qpos[0:3] = [80.0, 0.0, 0.65]
    quat = np.zeros(4)
    mujoco.mju_euler2Quat(quat, np.radians([20.0, 65.0, 0.0]), "xyz")
    sim.data.qpos[3:7] = quat
    mujoco.mj_forward(sim.model, sim.data)

    for _ in range(1500):
        sim.step(cmd_throttle=0.0)

    assert sim.data.ncon > 0
    bodies = (
        "airframe", "head_neck", "tail_gimbal",
        "wing_humerus_l", "wing_forearm_l", "wing_hand_l",
        "wing_humerus_r", "wing_forearm_r", "wing_hand_r",
    )
    min_z = min(
        float(sim.data.xpos[mujoco.mj_name2id(sim.model, mujoco.mjtObj.mjOBJ_BODY, name)][2])
        for name in bodies
    )
    assert min_z >= -0.002


def test_standing_foot_ground_reaction_force_matches_weight() -> None:
    sim = Stage4CliffSim()
    for _ in range(600):
        sim.step(cmd_throttle=0.0)

    grf = compute_foot_ground_reaction_n(sim.model, sim.data, foot_only=True)
    wt = float(np.sum(sim.model.body_mass)) * 9.80665
    assert 0.88 * wt <= grf[2] <= 1.12 * wt
    assert abs(grf[0]) < 0.5
    assert abs(grf[1]) < 0.5

    tel = sim.step_frame(substeps=8, aero_div=4)
    assert tel.pin_err_mm < 0.15


def test_live_telemetry_scope_http_and_sse_stream() -> None:
    scope = LiveTelemetryScope(host="127.0.0.1", port=0)
    url = scope.start()
    try:
        assert scope.port > 0
        scope.publish({
            "mode": "AIR_FLAP", "ias": 8.4, "vz": 0.6, "alt": 31.2, "agl": 31.2,
            "lift": 9.8, "thrust": 1.4, "drag": 0.9, "pitch": 5.5, "roll": -1.2,
            "hz": 3.7, "pwr": 72.5, "grf_z": 0.0, "pin": 0.012,
        })
        with urllib.request.urlopen(url, timeout=3) as resp:
            assert resp.status == 200
            html = resp.read().decode("utf-8")
            assert "Aquila" in html and "/stream" in html
        with urllib.request.urlopen(url + "stream", timeout=3) as sresp:
            first_line = sresp.readline().decode("utf-8")
            assert "AIR_FLAP" in first_line
    finally:
        scope.stop()


def test_live_scope_cmd_queue_and_history_endpoints() -> None:
    import json

    scope = LiveTelemetryScope(host="127.0.0.1", port=0)
    url = scope.start()
    try:
        scope.publish({"t": 0.25, "mode": "GROUND_WING", "lift": 3.1, "thrust": 1.8, "thr": 0.65, "g_wing": True})
        req = urllib.request.Request(
            url + "cmd",
            data=json.dumps({"cmd": "toggle_ground_wing", "value": None}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            assert resp.status == 200
            assert json.loads(resp.read().decode("utf-8"))["ok"] is True
        cmds = scope.pop_commands()
        assert cmds == [{"cmd": "toggle_ground_wing", "value": None}]
        assert scope.pop_commands() == []

        with urllib.request.urlopen(url + "history", timeout=3) as hresp:
            hist = json.loads(hresp.read().decode("utf-8"))
            assert len(hist["samples"]) == 1
            assert hist["samples"][0]["mode"] == "GROUND_WING"
    finally:
        scope.stop()


def test_stage4_cliff_exit_stability_across_throttles() -> None:
    for thr in (0.55, 0.85, 1.00):
        sim = Stage4CliffSim()
        peak_roll = 0.0
        for _ in range(18000):  # 9.0 s
            tel = sim.step(cmd_throttle=thr, cmd_pitch=0.0, aero_div=4, skip_wingspan=True, c_substeps=1)
            if tel is not None:
                peak_roll = max(peak_roll, abs(tel.roll_deg))
        tel_end = sim.step(cmd_throttle=thr, cmd_pitch=0.0)
        assert tel_end.mode == "AIR_FLAP", f"thr={thr} ended in {tel_end.mode}"
        assert peak_roll < 25.0, f"thr={thr} rolled too far: peak={peak_roll:.1f}"
        assert tel_end.pos_world[0] > 20.0


def test_stage4_ground_wing_upright_and_cliff_takeoff() -> None:
    # 1. Flat Z=0 runway in GROUND_WING stays dead upright at thr=0.50 and thr=1.00
    for thr in (0.50, 1.00):
        sim = Stage4CliffSim()
        sim.data.qpos[0] = 25.0
        sim.data.qpos[2] -= 36.0
        mujoco.mj_forward(sim.model, sim.data)
        sim.set_ground_wing_mode(True)
        for _ in range(7000):  # 3.5 s
            tel = sim.step(cmd_throttle=thr, aero_div=4, skip_wingspan=True)
        tel = sim.step(cmd_throttle=thr)
        assert tel.mode == "GROUND_WING"
        assert abs(tel.pitch_deg) < 12.0
        assert abs(tel.roll_deg) < 12.0
        assert tel.flap_hz > 2.2

    # 2. Cliff deck GROUND_WING walks straight off ledge into climbing AIR_FLAP
    sim2 = Stage4CliffSim()
    sim2.set_ground_wing_mode(True)
    for _ in range(21000):  # 10.5 s
        sim2.step(cmd_throttle=1.0, aero_div=4, skip_wingspan=True)
    tel2 = sim2.step(cmd_throttle=1.0)
    assert tel2.mode == "AIR_FLAP"
    assert tel2.pos_world[0] > 25.0
    assert tel2.pos_world[2] > 24.0
    assert abs(tel2.roll_deg) < 12.0
    assert tel2.flap_hz > 3.8


def test_stage4_steep_nose_dive_and_safe_pullup() -> None:
    sim = Stage4CliffSim()
    min_pitch = 99.0
    min_agl = 99.0
    for step_idx in range(22000):  # 11.0 s
        if sim.data.xpos[sim.id_airframe][0] > 4.3 and step_idx < 17600:
            sim.set_swoop_request(True)
        else:
            sim.set_swoop_request(False)
        tel = sim.step(cmd_throttle=0.85, cmd_pitch=0.0, aero_div=4, skip_wingspan=(step_idx % 20 != 0))
        if tel is not None:
            if tel.mode == "AIR_SWOOP":
                min_pitch = min(min_pitch, tel.pitch_deg)
            if step_idx > 8000:
                min_agl = min(min_agl, tel.altitude_agl_m)
    tel_end = sim.step(cmd_throttle=0.85, cmd_pitch=0.0)
    assert min_pitch < -38.0
    assert min_agl >= 1.0
    assert tel_end.mode == "AIR_FLAP"

