"""
Stage 4 Alpine Cliff World, Real Gravity Flight, Tail Overhaul & Brisk Walking Gate Tests (`pytest`):
Verifies:
  1. 0.950 kg eagle spawned cleanly atop Z=36.0 m sheer Alpine cliff overlook (`cliff_sheer` drop < 1 m past X=4).
  2. Brisk zero-cheat bipedal walking (`~0.42 m/s`), symmetric L/R steering, and calm ground tail posture
     (RMS delta < 3.0 deg / 0.25 s instead of old +/-25 deg jitter).
  3. 0.0 m/s calm-air cliff walk-off -> gravity stoop acceleration -> DeLaurier forward cruise -> [8] climb
     against gravity -> 0 Hz motor-off soar glide -> [9] M-swoop dive -> coordinated bank turn with tail
     roll/yaw/spread -> [F] wide-tail level flare brake.
  4. Thermal updrafts and flat-ground jump recovery onto feet without belly skidding.
"""
from __future__ import annotations

import math
from pathlib import Path

import mujoco
import numpy as np
import pytest

from aquila_sim_v2.assembly.physics.stage4_cliff_sim import Stage4CliffSim

M3_MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "full_bird"


def test_stage4_cliff_scene_and_spawn() -> None:
    assert (M3_MESH_DIR / "stage4_cliff_heightmap.png").exists()
    sim = Stage4CliffSim()
    assert sim.total_mass_kg == pytest.approx(0.950, abs=0.025)
    for _ in range(800):
        tel = sim.step(cmd_throttle=0.0)
    assert tel.mode == "STAND"
    assert tel.altitude_asl_m == pytest.approx(36.28, abs=0.12)
    assert tel.altitude_agl_m < 0.34
    assert tel.foot_clearance_m < 0.025
    assert abs(tel.roll_deg) < 6.0
    assert abs(tel.pitch_deg) < 8.0
    assert sim.env.surface_height_m(5.0, 0.0) < 1.0


def test_stage4_brisk_walk_and_calm_ground_tail() -> None:
    sim = Stage4CliffSim()
    tr, tp, ty = [], [], []
    max_roll = max_pitch = 0.0

    # Walk briskly for 2.25 s strictly inside deck (X = 2.50 -> ~3.45 m) with 0 fake body forces
    for _ in range(9):
        for _ in range(500):  # 0.25 s blocks
            tel = sim.step(cmd_throttle=0.78, cmd_turn=0.0, ridge_wind_mps=0.0)
            assert tel.mode in ("STAND", "WALK")
            max_roll = max(max_roll, abs(tel.roll_deg))
            max_pitch = max(max_pitch, abs(tel.pitch_deg))
        tr.append(tel.tail_roll_deg)
        tp.append(tel.tail_pitch_deg)
        ty.append(tel.tail_yaw_deg)

    assert tel.pos_world[0] >= 3.30
    assert max_roll < 15.0
    assert max_pitch < 16.0
    assert tel.fold_pct >= 94.0
    # Overhauled calm ground tail: zero violent +/-25 deg snapping every step
    assert float(np.sqrt(np.mean(np.diff(tr) ** 2))) < 3.0
    assert float(np.sqrt(np.mean(np.diff(tp) ** 2))) < 3.0
    assert float(np.sqrt(np.mean(np.diff(ty) ** 2))) < 3.0

    # Steer Left then Right symmetrically while walking on plateau
    sim.reset()
    yaw0 = sim.step(cmd_throttle=0.0).yaw_deg
    for _ in range(2600):
        tel_l = sim.step(cmd_throttle=0.78, cmd_turn=-0.85)
    assert tel_l.yaw_deg - yaw0 > 12.0
    yaw_mid = tel_l.yaw_deg
    for _ in range(3200):
        tel_r = sim.step(cmd_throttle=0.78, cmd_turn=+0.85)
    assert tel_r.yaw_deg - yaw_mid < -12.0


def test_stage4_calm_air_gravity_cliff_flight_and_tail_maneuvers() -> None:
    sim = Stage4CliffSim()

    # 1. Walk off sheer cliff edge into 0.0 m/s CALM air (no stationary wind fan!)
    max_span_1 = 0.0
    for _ in range(16000):  # 8.0 s
        t = sim.step(cmd_throttle=0.82, cmd_turn=0.0, cmd_pitch=0.05, ridge_wind_mps=0.0)
        max_span_1 = max(max_span_1, t.wingspan_m)
    assert t.mode == "AIR_FLAP"
    assert t.pos_world[0] > 18.0
    assert t.airspeed_mps > 6.5
    assert t.ground_speed_mps > 6.5
    assert abs(t.roll_deg) < 20.0
    assert max_span_1 > 1.38
    assert t.wingspan_m > 0.95  # Instantaneous sample may be in active Fan & Mulleners upstroke tuck
    assert t.pin_err_mm < 0.35

    # 2. [8] Power Climb burst against gravity in 0.0 m/s still air
    vz_peak = -10.0
    thrust_peak = -10.0
    for _ in range(6000):  # 3.0 s
        t_cl = sim.step(cmd_throttle=0.95, cmd_turn=0.0, cmd_pitch=+0.75)
        vz_peak = max(vz_peak, float(t_cl.vel_world[2]))
        thrust_peak = max(thrust_peak, float(t_cl.thrust_n))
    assert vz_peak > 2.2
    assert thrust_peak > 10.0
    assert t_cl.flap_hz > 4.5

    # 3. Motor-Off Glide / Soar (`AIR_SOAR`): zero flapping, wide span, real gentle gravity sink
    sim.set_air_flap_latch(False)
    for _ in range(4000):  # 2.0 s
        t_soar = sim.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0)
    assert t_soar.mode == "AIR_SOAR"
    assert t_soar.flap_hz < 0.35
    assert t_soar.wingspan_m >= 1.35
    assert float(t_soar.vel_world[2]) < -0.10
    assert t_soar.airspeed_mps > 6.3

    # 4. [9] Folded M-Swoop Gravity Dive: wings tuck, tail darts narrow, gravity boosts speed > 11.5 m/s
    for _ in range(5000):  # 2.5 s
        t_dive = sim.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=-0.75)
    assert t_dive.mode == "AIR_SWOOP"
    assert 30.0 <= t_dive.fold_pct <= 54.0
    assert t_dive.pitch_deg < -12.0
    assert t_dive.tail_spread_pct < 20.0
    assert t_dive.airspeed_mps > 11.4

    # 5. Deep Eagle Coordinated Bank Turn & Fast Dive Pull-Up (< 1.0 s) with inside-wing tuck & low tail-yaw drag
    sim.set_air_flap_latch(True)
    yaw_pre = t_dive.yaw_deg
    max_roll = 0.0
    max_tail_r = 0.0
    max_tail_y = 0.0
    pullup_time_s = None
    for i in range(4000):  # 2.0 s
        t_turn = sim.step(cmd_throttle=0.85, cmd_turn=+0.85, cmd_pitch=+0.20)
        max_roll = max(max_roll, t_turn.roll_deg)
        max_tail_r = max(max_tail_r, t_turn.tail_roll_deg)
        max_tail_y = max(max_tail_y, t_turn.tail_yaw_deg)
        if pullup_time_s is None and float(t_turn.vel_world[2]) > 0.0:
            pullup_time_s = (i + 1) * sim.dt
    assert pullup_time_s is not None and pullup_time_s < 1.0
    assert 35.0 < max_roll < 55.0
    assert t_turn.yaw_deg - yaw_pre < -50.0
    assert max_tail_r > 20.0
    assert 4.0 < max_tail_y < 14.0
    assert t_turn.tail_spread_pct > 75.0

    # 6. [F] Flare Airbrake: wings level, nose up, full tail fan open, slows smoothly without tumble
    v_pre_flare = t_turn.airspeed_mps
    sim.set_perch_request(True)
    for _ in range(3000):  # 1.5 s
        t_fl = sim.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0)
    assert t_fl.mode == "AIR_FLARE"
    assert abs(t_fl.roll_deg) < 15.0
    assert t_fl.pitch_deg > 5.0
    assert t_fl.tail_spread_pct >= 90.0
    assert t_fl.airspeed_mps < v_pre_flare
    assert np.all(np.isfinite(sim.data.qpos))


def test_stage4_thermal_updraft_and_flat_hop_recovery() -> None:
    sim = Stage4CliffSim()
    # Direct thermal probe over center of primary valley thermal (120, 60, z=45)
    w_th = sim.env.wind_velocity_enu(np.array([120.0, 60.0, 45.0]))
    assert float(w_th[2]) > 1.0

    # Jumping inland on plateau in calm air touches back down cleanly onto feet without stuck skidding
    for _ in range(400):
        sim.step(cmd_throttle=0.0)
    sim.trigger_jump()
    for _ in range(2800):  # 1.4 s
        t = sim.step(cmd_throttle=0.85)
    assert t.mode in ("STAND", "WALK")
    assert abs(t.roll_deg) < 18.0
    assert abs(t.pitch_deg) < 20.0


def test_stage4_flat_ground_wing_sprint_and_jump() -> None:
    sim = Stage4CliffSim()
    for wind_mps in (0.0, 3.5):
        sim.reset()
        sim.data.qpos[0:3] = [20.0, 0.0, 0.285]
        sim.data.qvel[:] = 0.0
        mujoco.mj_forward(sim.model, sim.data)
        for _ in range(400):
            sim.step(cmd_throttle=0.0, ridge_wind_mps=wind_mps)
        for _ in range(int(3.0 / sim.dt)):
            t = sim.step(cmd_throttle=1.0, ground_wing_mode=True, ridge_wind_mps=wind_mps)
        assert t.mode == "GROUND_WING"
        assert abs(t.pitch_deg) < 12.0
        assert abs(t.roll_deg) < 12.0

    # Calm-air [Enter] jump in GROUND_WING lands back upright cleanly
    sim.reset()
    sim.data.qpos[0:3] = [20.0, 0.0, 0.285]
    sim.data.qvel[:] = 0.0
    mujoco.mj_forward(sim.model, sim.data)
    for _ in range(800):
        sim.step(cmd_throttle=0.85, ground_wing_mode=True, ridge_wind_mps=0.0)
    sim.trigger_jump()
    for _ in range(int(2.0 / sim.dt)):
        t_j = sim.step(cmd_throttle=0.85, cmd_pitch=0.30, ground_wing_mode=True, ridge_wind_mps=0.0)
    assert t_j.mode == "GROUND_WING"
    assert abs(t_j.pitch_deg) < 12.0
    assert abs(t_j.roll_deg) < 12.0


def test_stage4_imu_sensors_and_wingbeat_filter() -> None:
    sim = Stage4CliffSim()
    for _ in range(800):
        t = sim.step(cmd_throttle=0.0)
    assert t.touch_l_n + t.touch_r_n == pytest.approx(9.32, abs=0.8)
    assert abs(t.imu_roll_deg - t.roll_deg) < 2.5
    assert abs(t.imu_pitch_deg - t.pitch_deg) < 2.5

    # Launch into air and verify foot touch drops to ~0 N while IMU continues tracking true attitude
    for _ in range(14000):
        t_air = sim.step(cmd_throttle=0.85, cmd_pitch=0.05, aero_div=4)
    assert t_air.mode == "AIR_FLAP"
    assert t_air.touch_l_n < 0.05 and t_air.touch_r_n < 0.05
    assert abs(t_air.imu_roll_deg - t_air.roll_deg) < 6.0
    assert abs(t_air.imu_pitch_deg - t_air.pitch_deg) < 8.0


def test_stage4_stumble_capture_and_highspeed_landing_runout() -> None:
    sim = Stage4CliffSim()
    # 1. Walk on cliff deck then kick laterally & forward — capture-point step recovers balance upright
    for _ in range(1600):
        sim.step(cmd_throttle=0.78)
    sim.data.qvel[sim.d_root + 1] += 0.28
    sim.data.qvel[sim.d_root + 0] += 0.30
    sim.data.qvel[sim.d_root + 3] += 0.15
    for _ in range(2400):  # 1.2 s recovery walk
        t_rec = sim.step(cmd_throttle=0.45)
    assert abs(t_rec.roll_deg) < 20.0
    assert abs(t_rec.pitch_deg) < 20.0

    # 2. Natural unposed flare landing (2.6 m/s @ 0.55 m AGL) -> AIR_FLARE -> LAND_RUNOUT -> STAND upright
    sim.reset()
    sim.data.qpos[0:3] = [30.0, 0.0, 0.55]
    sim.data.qvel[sim.d_root:sim.d_root + 3] = [2.6, 0.0, -0.25]
    mujoco.mj_forward(sim.model, sim.data)
    sim._sync_imu_from_pose()
    sim._phase = "AIR_FLIGHT"
    sim._mode_t = 0.8
    sim.set_perch_request(True)

    saw_flare = False
    saw_runout = False
    max_abs_p = 0.0
    max_abs_r = 0.0
    for _ in range(5000):  # 2.5 s
        t_ld = sim.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0, aero_div=4)
        saw_flare = saw_flare or (t_ld.mode == "AIR_FLARE")
        saw_runout = saw_runout or (t_ld.mode == "LAND_RUNOUT")
        max_abs_p = max(max_abs_p, abs(t_ld.pitch_deg))
        max_abs_r = max(max_abs_r, abs(t_ld.roll_deg))
    assert saw_flare and saw_runout
    assert t_ld.mode == "STAND"
    assert t_ld.ground_speed_mps < 0.35
    assert max_abs_p < 20.0
    assert max_abs_r < 10.0
    assert abs(t_ld.pitch_deg) < 6.0
    assert abs(t_ld.roll_deg) < 6.0


import json as _json
import math as _math
import urllib.request as _urllib_req
import mujoco as _mujoco

from aquila_sim_v2.assembly.viewers.aero_overlay import (
    append_aero_scene_vectors,
    apply_eagle_cover_appearance,
)
from aquila_sim_v2.assembly.viewers.live_scope import LiveTelemetryScope


def _spawn_air_for_autoland(
    sim: Stage4CliffSim,
    x: float,
    y: float,
    z: float,
    vx: float = 7.5,
    vz: float = -0.20,
) -> None:
    sim.reset()
    sim._phase = "AIR_FLIGHT"
    sim._air_submode = "AIR_SOAR"
    sim._mode_t = 0.0
    sim.data.qpos[0:3] = [x, y, z]
    sim.data.qpos[3:7] = [1.0, 0.0, 0.0, 0.0]
    sim.data.qvel[:] = 0.0
    sim.data.qvel[0] = vx
    sim.data.qvel[2] = vz
    _mujoco.mj_forward(sim.model, sim.data)
    sim._sync_imu_from_pose()


def test_stage4_flat_world_terrain_and_spawn() -> None:
    sim_flat = Stage4CliffSim(world="flat")
    assert sim_flat.env.flat_world is True
    for xy in (-300.0, -120.0, -25.0, 0.0, 25.0, 120.0, 300.0):
        assert sim_flat.env.surface_height_m(xy, 0.0) == 0.0
        assert sim_flat.env.surface_height_m(0.0, xy) == 0.0
    z_loc, slope = sim_flat.terrain_slope_at(45.0, -30.0)
    assert abs(z_loc) <= 0.02
    assert slope == 0.0

    sim_flat.reset()
    tel = sim_flat.step(aero_div=4, skip_wingspan=False)
    assert tel is not None
    assert tel.world_mode == "flat"
    assert abs(tel.roll_deg) < 4.0
    assert abs(tel.pitch_deg) < 6.0
    assert 0.22 <= tel.altitude_agl_m <= 0.36
    assert tel.ground_speed_mps < 0.25

    _spawn_air_for_autoland(sim_flat, 0.0, 0.0, 14.0, vx=7.5)
    for k in range(400):
        t = sim_flat.step(cmd_throttle=0.0, cmd_turn=0.0, cmd_pitch=0.0, aero_div=4, skip_wingspan=(k % 40 != 0))
        if t is not None:
            tel = t
    assert tel.world_mode == "flat"
    assert abs(tel.roll_deg) < 5.0
    assert tel.altitude_agl_m > 8.0

    sim_cliff = Stage4CliffSim(world="cliff")
    assert sim_cliff.env.flat_world is False
    assert sim_cliff.env.surface_height_m(0.0, 0.0) > 30.0
    sim_cliff.reset()
    tel_c = sim_cliff.step(aero_div=4, skip_wingspan=False)
    assert tel_c is not None
    assert tel_c.world_mode == "cliff"


def test_stage4_autoland_best_and_target_flat_and_cliff() -> None:
    scenarios = [
        ("flat", 0.0, 0.0, 14.0, 7.5, None, 52000, None),
        ("flat", 0.0, 0.0, 14.0, 7.5, (90.0, 10.0), 52000, 25.0),
        ("cliff", 0.0, 0.0, 42.0, 7.5, None, 52000, None),
        ("cliff", 0.0, 0.0, 42.0, 7.5, (145.0, -12.0), 86000, 20.0),
    ]
    for world, x0, y0, z0, vx0, target, max_steps, max_dist in scenarios:
        sim = Stage4CliffSim(world=world)
        _spawn_air_for_autoland(sim, x0, y0, z0, vx=vx0)
        sim.start_autoland(target_xy=target)
        last_tel = None
        max_roll = 0.0
        for k in range(max_steps):
            t = sim.step(aero_div=4, skip_wingspan=(k % 40 != 0))
            if t is not None:
                last_tel = t
                max_roll = max(max_roll, abs(t.roll_deg))
            if sim._phase == "STAND" and sim._al_stage == "LANDED" and sim._mode_t > 1.0:
                break
        if last_tel is None:
            last_tel = sim.step(aero_div=4, skip_wingspan=False)
        assert last_tel is not None
        assert sim._phase == "STAND"
        assert sim._al_stage == "LANDED"
        assert abs(last_tel.roll_deg) < 10.0
        assert abs(last_tel.pitch_deg) < 15.0
        assert last_tel.ground_speed_mps < 0.35
        assert last_tel.altitude_agl_m > 0.22
        assert max_roll < 25.0
        if target is not None and max_dist is not None:
            dist = _math.hypot(float(last_tel.pos_world[0]) - target[0], float(last_tel.pos_world[1]) - target[1])
            assert dist < max_dist

    # Verify cancel_autoland() cleanly returns flight control to pilot commands mid-flight
    sim_cancel = Stage4CliffSim(world="flat")
    _spawn_air_for_autoland(sim_cancel, 0.0, 0.0, 14.0, vx=7.5)
    sim_cancel.start_autoland(target_xy=(90.0, 10.0))
    for k in range(200):
        sim_cancel.step(aero_div=4, skip_wingspan=(k % 40 != 0))
    assert sim_cancel._al_active is True
    sim_cancel.cancel_autoland()
    tel_man = sim_cancel.step(cmd_throttle=0.85, cmd_turn=0.0, cmd_pitch=0.10, aero_div=4, skip_wingspan=False)
    assert tel_man is not None
    assert tel_man.autoland_active is False
    assert tel_man.autoland_stage == "OFF"
    assert abs(float(sim_cancel.data.ctrl[0]) - 0.85) < 1e-6
    assert abs(float(sim_cancel.data.ctrl[2]) - 0.10) < 1e-6


def test_stage4_live_scope_cmd_queue_and_autoland_overlay() -> None:
    scope = LiveTelemetryScope(port=0)
    try:
        url = scope.start()
        assert url == scope.url
        assert not url.endswith(":0")
        with _urllib_req.urlopen(f"{url}/", timeout=3.0) as resp:
            assert resp.status == 200
            html = resp.read().decode("utf-8")
            assert "autoland_target" in html

        payloads = [
            {"cmd": "toggle_world"},
            {"cmd": "autoland_best"},
            {"cmd": "autoland_cancel"},
            {"cmd": "autoland_target", "x": 85.0, "y": -10.0},
        ]
        for body in payloads:
            req = _urllib_req.Request(
                f"{url}/cmd",
                data=_json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _urllib_req.urlopen(req, timeout=3.0) as resp:
                assert resp.status == 200
                res = _json.loads(resp.read().decode("utf-8"))
                assert res.get("ok") is True

        drained = scope.pop_commands()
        assert len(drained) == 4
        assert [c["cmd"] for c in drained] == [
            "toggle_world",
            "autoland_best",
            "autoland_cancel",
            "autoland_target",
        ]
        assert drained[3]["x"] == 85.0 and drained[3]["y"] == -10.0
        assert scope.pop_commands() == []
    finally:
        scope.stop()

    sim = Stage4CliffSim(world="flat")
    _spawn_air_for_autoland(sim, 0.0, 0.0, 14.0, vx=7.5)
    sim.start_autoland(target_xy=(90.0, 10.0))
    tel = sim.step(aero_div=4, skip_wingspan=False)
    assert tel is not None and tel.autoland_active is True
    scn = _mujoco.MjvScene(sim.model, maxgeom=1000)
    append_aero_scene_vectors(scn, sim, tel, show_vectors=False)
    assert scn.ngeom >= 2


def test_stage4_spawn_cliff_only_plain_world() -> None:
    from pathlib import Path

    xml_path = Path(__file__).resolve().parents[1] / "assembly" / "mjcf" / "stage4_cliff_bird.xml"
    xml = xml_path.read_text(encoding="utf-8")
    assert 'name="cliff_plateau"' in xml
    assert 'name="cliff_base_wall"' in xml
    assert 'name="flat_ground"' in xml
    assert "pine_tr_" not in xml
    assert "pine_crown_" not in xml
    assert "<hfield" not in xml
    assert "thermal_cue_" not in xml
    assert "perch_rail" not in xml

    sim = Stage4CliffSim(world="cliff")
    assert sim.env.surface_height_m(0.0, 0.0) == 36.0
    assert sim.env.surface_height_m(2.5, 0.0) == 36.0
    for x_m, y_m in [(25.0, 0.0), (150.0, 90.0), (-60.0, 0.0), (0.0, 30.0), (350.0, -120.0)]:
        assert sim.env.surface_height_m(x_m, y_m) == 0.0


def test_stage4_ground_flap_stationary_without_walking() -> None:
    sim = Stage4CliffSim(world="flat")
    for _ in range(400):
        sim.step(cmd_throttle=0.0, aero_div=4, skip_wingspan=True)
    x0 = float(sim.data.xpos[sim.id_airframe][0])
    y0 = float(sim.data.xpos[sim.id_airframe][1])
    sim.set_ground_flap_only(True)
    max_hz = 0.0
    for k in range(6000):  # 3.0 s
        tel = sim.step(cmd_throttle=0.55, aero_div=4, skip_wingspan=(k % 50 != 0))
        if tel is not None:
            max_hz = max(max_hz, tel.flap_hz)
    tel_end = sim.step(cmd_throttle=0.55)
    assert tel_end.mode == "GROUND_FLAP"
    assert max_hz > 2.2
    assert abs(float(tel_end.pos_world[0]) - x0) < 0.20
    assert abs(float(tel_end.pos_world[1]) - y0) < 0.20
    assert abs(tel_end.roll_deg) < 8.0
    assert abs(tel_end.pitch_deg) < 10.0


def test_stage4_flat_natural_wing_takeoff_and_scope_controls() -> None:
    sim = Stage4CliffSim(world="flat")
    for _ in range(400):
        sim.step(cmd_throttle=0.0, aero_div=4, skip_wingspan=True)
    sim.start_wing_takeoff()
    seen_phases: set[str] = set()
    max_agl = 0.0
    for k in range(20000):  # 10.0 s
        tel = sim.step(aero_div=4, skip_wingspan=(k % 100 != 0))
        if tel is not None:
            seen_phases.add(tel.mode)
            max_agl = max(max_agl, tel.altitude_agl_m)
    tel_end = sim.step()
    assert "CROUCH_PRELOAD" not in seen_phases
    assert "CATAPULT_LAUNCH" not in seen_phases
    assert "GROUND_WING" in seen_phases
    assert "AIR_FLAP" in seen_phases
    assert max_agl > 8.0
    assert tel_end.mode == "AIR_FLAP"
    assert tel_end.altitude_agl_m > 8.0
    assert tel_end.airspeed_mps > 8.0
    assert abs(tel_end.roll_deg) < 12.0

    # Verify new Live Scope dashboard controls & HUD readouts
    scope = LiveTelemetryScope(port=0)
    try:
        url = scope.start()
        with _urllib_req.urlopen(f"{url}/", timeout=3.0) as resp:
            html = resp.read().decode("utf-8")
            for needle in ("wing_takeoff", "toggle_ground_flap", "kSpan", "kTail", "kCam"):
                assert needle in html
        for body in ({"cmd": "toggle_ground_flap"}, {"cmd": "wing_takeoff"}):
            req = _urllib_req.Request(
                f"{url}/cmd",
                data=_json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _urllib_req.urlopen(req, timeout=3.0) as resp:
                assert resp.status == 200
        cmds = scope.pop_commands()
        assert [c["cmd"] for c in cmds] == ["toggle_ground_flap", "wing_takeoff"]
    finally:
        scope.stop()


def test_stage4_eagle_cover_and_xray_toggle() -> None:
    from pathlib import Path
    import numpy as _np

    mjcf_dir = Path(__file__).resolve().parents[1] / "assembly" / "mjcf"
    cover_geoms = (
        "body_mantle_cover",
        "body_breast_cover",
        "neck_collar_cover",
        "brow_cover",
        "cere_cover",
        "wing_covert_geom_l",
        "wing_covert_geom_r",
        "tail_covert_geom",
        "hip_yoke_cover_l",
        "hip_yoke_cover_r",
        "thigh_cover_geom_l",
        "thigh_cover_geom_r",
        "shin_cover_geom_l",
        "shin_cover_geom_r",
        "tarsus_cover_geom_l",
        "tarsus_cover_geom_r",
        "eye_iris_l",
        "eye_iris_r",
    )
    for xml_name in ("stage3_integrated_bird.xml", "stage4_cliff_bird.xml", "stage4_flat_bird.xml"):
        txt = (mjcf_dir / xml_name).read_text(encoding="utf-8")
        for gname in cover_geoms:
            assert f'name="{gname}"' in txt

    sim = Stage4CliffSim(world="flat")
    total_mass = float(_np.sum(sim.model.body_mass))
    assert abs(total_mass - 0.9502) < 0.002

    for gname in cover_geoms:
        gid = _mujoco.mj_name2id(sim.model, _mujoco.mjtObj.mjOBJ_GEOM, gname)
        assert gid >= 0
        assert int(sim.model.geom_contype[gid]) == 0
        assert int(sim.model.geom_conaffinity[gid]) == 0

    mid_mantle = _mujoco.mj_name2id(sim.model, _mujoco.mjtObj.mjOBJ_MATERIAL, "mat_cover_mantle")
    mid_head = _mujoco.mj_name2id(sim.model, _mujoco.mjtObj.mjOBJ_MATERIAL, "mat_head_gold")
    mid_cere = _mujoco.mj_name2id(sim.model, _mujoco.mjtObj.mjOBJ_MATERIAL, "mat_cover_cere")
    assert mid_mantle >= 0 and mid_head >= 0 and mid_cere >= 0

    apply_eagle_cover_appearance(sim.model, "COVERED", "GOLDEN")
    assert abs(float(sim.model.mat_rgba[mid_mantle, 3]) - 1.0) < 1e-5
    assert float(sim.model.mat_rgba[mid_head, 0]) < 0.70

    apply_eagle_cover_appearance(sim.model, "XRAY", "GOLDEN")
    assert abs(float(sim.model.mat_rgba[mid_mantle, 3]) - 0.22) < 1e-5
    assert abs(float(sim.model.mat_rgba[mid_cere, 3]) - 0.85) < 1e-5

    apply_eagle_cover_appearance(sim.model, "SKELETON", "BALD")
    assert abs(float(sim.model.mat_rgba[mid_mantle, 3]) - 0.0) < 1e-5
    assert float(sim.model.mat_rgba[mid_head, 0]) > 0.90

    scope = LiveTelemetryScope(port=0)
    try:
        url = scope.start()
        with _urllib_req.urlopen(f"{url}/", timeout=3.0) as resp:
            html = resp.read().decode("utf-8")
            assert "toggle_cover_mode" in html and "toggle_livery" in html
            assert "toggle_wind" in html and "toggle_lidar_rays" in html
            assert "kLidar" in html and "kFan" in html and "kNav" in html and "kTouch" in html
        for body in ({"cmd": "toggle_cover_mode"}, {"cmd": "toggle_livery"}):
            req = _urllib_req.Request(
                f"{url}/cmd",
                data=_json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with _urllib_req.urlopen(req, timeout=3.0) as resp:
                assert resp.status == 200
        cmds = scope.pop_commands()
        assert [c["cmd"] for c in cmds] == ["toggle_cover_mode", "toggle_livery"]
    finally:
        scope.stop()


def test_stage4_onboard_sensors_lidar_encoders_and_cliff_drop() -> None:
    import numpy as _np

    sim = Stage4CliffSim(world="cliff")
    assert sim.model.nsensor >= 50
    tel0 = sim.step_frame(substeps=8, aero_div=4)
    sf = sim.sensors.frame

    # Zero self-hit obstructions across all 7 LiDAR rays at STAND
    assert 0.22 <= tel0.lidar_agl_m <= 0.36
    assert abs(tel0.cliff_drop_m) < 0.25
    for k, d_m in sf.lidar_ranges.items():
        assert d_m > 0.14, f"{k} self-hit at {d_m}"

    # Pitot reads simulated headwind physically and magnetometer matches heading ~0 deg
    sim.data.ctrl[3] = 4.5
    tel_w = sim.step_frame(substeps=8, aero_div=4)
    assert abs(tel_w.pitot_airspeed_mps - tel_w.airspeed_mps) < 0.15
    assert tel_w.pitot_airspeed_mps > 3.0
    assert abs(tel_w.yaw_mag_deg) < 4.0

    # Place bird 0.28 m before the 36 m cliff lip (feet on plateau X=3.71, nose LiDAR looking past X=4.0)
    sim.reset()
    sim.data.qpos[0] = 3.72
    sim.data.ctrl[0] = 0.45
    _mujoco.mj_forward(sim.model, sim.data)
    sim.sensors.update(sim.data, r_body_est=sim._imu_rot_mat(), force_refresh=True)
    assert sim.sensors.frame.cliff_drop_m > 10.0

    # Verify Auto-Land picks valid LiDAR valley spot from airborne pose (zero terrain oracle calls)
    sim_air = Stage4CliffSim(world="cliff")
    _spawn_air_for_autoland(sim_air, 0.0, 0.0, 42.0, vx=7.5)
    tx, ty, tz = sim_air.start_autoland(None)
    assert tx > 15.0
    assert abs(tz) < 2.5
    t_al = sim_air.step_frame(substeps=8, aero_div=4)
    assert t_al.autoland_active is True
    assert abs(sim_air.sensors.frame.enc["enc_crk_l"] - float(sim_air.data.qpos[sim_air.q_crk_l])) < 0.01
    assert len(_np.asarray(sim_air.sensors._scan_pts)) >= 4


def test_stage4_no_internal_overlaps_and_depth_grid_eye_cam() -> None:
    import numpy as _np

    sim = Stage4CliffSim(world="cliff")
    m, d = sim.model, sim.data
    _mujoco.mj_forward(m, d)

    # Eagle-eye POV camera exists on head_neck
    assert _mujoco.mj_name2id(m, _mujoco.mjtObj.mjOBJ_CAMERA, "eagle_eye_cam") >= 0

    def _world_aabb(gname: str) -> tuple[_np.ndarray, _np.ndarray]:
        gid = _mujoco.mj_name2id(m, _mujoco.mjtObj.mjOBJ_GEOM, gname)
        assert gid >= 0, gname
        pos = d.geom_xpos[gid]
        rmat = d.geom_xmat[gid].reshape(3, 3)
        sz = m.geom_size[gid]
        gtype = m.geom_type[gid]
        if gtype == _mujoco.mjtGeom.mjGEOM_MESH:
            mid = m.geom_dataid[gid]
            va, vn = m.mesh_vertadr[mid], m.mesh_vertnum[mid]
            pts = (m.mesh_vert[va:va + vn] @ rmat.T) + pos
            return pts.min(axis=0), pts.max(axis=0)
        if gtype == _mujoco.mjtGeom.mjGEOM_BOX:
            exts = _np.abs(rmat) @ sz
            return pos - exts, pos + exts
        r, h = sz[0], sz[1]
        exts = _np.array([
            abs(rmat[0, 2]) * h + r * _np.hypot(rmat[0, 0], rmat[0, 1]),
            abs(rmat[1, 2]) * h + r * _np.hypot(rmat[1, 0], rmat[1, 1]),
            abs(rmat[2, 2]) * h + r * _np.hypot(rmat[2, 0], rmat[2, 1]),
        ])
        return pos - exts, pos + exts

    for bs in (-0.014, 0.0, 0.014):
        d.qpos[sim.q_bat] = bs
        _mujoco.mj_forward(m, d)
        for ga in ("firewall_l", "firewall_r", "sh_col_l", "sh_col_r", "lipo_geom"):
            amin, amax = _world_aabb(ga)
            for gb in ("g60_l", "g60_r", "g48_l", "g48_r", "g10_l", "g10_r", "g12_l", "g12_r", "bell_l", "bell_r", "stator_l", "stator_r", "lay_rod_l", "lay_rod_r", "conrod_geom_l", "conrod_geom_r"):
                bmin, bmax = _world_aabb(gb)
                ov = _np.minimum(amax, bmax) - _np.maximum(amin, bmin)
                assert not _np.all(ov > 0.0005), f"Overlap (bat={bs}) {ga} vs {gb}: {ov}"

    # Full 7x5 (35-ray) head depth grid + 3D terrain points populated cleanly without self-hits
    sim.sensors.update(d, r_body_est=sim._imu_rot_mat(), force_refresh=True)
    dg = sim.sensors.frame.depth_grid
    assert len(dg) == 5 and all(len(row) == 7 for row in dg)
    assert all(val > 0.14 for row in dg for val in row)
    assert len(sim.sensors.frame.depth_pts_rel) == 35
    assert all(len(pt) == 3 for pt in sim.sensors.frame.depth_pts_rel)


def test_stage4_wing_fold_collapse_ground_lift_and_live_scope_js() -> None:
    import re
    import shutil
    import subprocess
    import urllib.request
    from pathlib import Path
    import numpy as _np
    from aquila_sim_v2.assembly.viewers.live_scope import LiveTelemetryScope, _HTML_PAGE

    sim = Stage4CliffSim(world="cliff")
    tel0 = sim.step(0.002)
    assert tel0.lift_n < 0.15

    ao_open = sim.aero.compute(_np.array([11.0, 0.0, -0.4]), _np.zeros(3), 0.1, 0.0, 0.0, 0.1, 0.0, 0.0, 0.0, 0.0, 0.04, 0.82, 0.0, 0.0, 0.0, 0.3, 0.0, 20.0, 1.225, leg_retract_frac=1.0)
    ao_closed = sim.aero.compute(_np.array([11.0, 0.0, -0.4]), _np.zeros(3), 0.1, 0.0, 0.0, 0.1, 0.0, 0.0, 0.0, 1.0, 0.04, 0.82, 0.0, 0.0, 0.0, 0.3, 0.0, 20.0, 1.225, leg_retract_frac=1.0)
    ao_legs_down = sim.aero.compute(_np.array([11.0, 0.0, -0.4]), _np.zeros(3), 0.1, 0.0, 0.0, 0.1, 0.0, 0.0, 0.0, 0.0, 0.04, 0.82, 0.0, 0.0, 0.0, 0.3, 0.0, 20.0, 1.225, leg_retract_frac=0.0)
    assert ao_closed.lift_n < 0.15 * ao_open.lift_n
    assert ao_legs_down.drag_n > ao_open.drag_n

    # Live Scope HTML/JS has no duplicate const declarations, no undefined fitCanvas, and includes Wind Vis
    assert _HTML_PAGE.count('id="kLidar"') == 1
    assert _HTML_PAGE.count("const btnW ") == 0
    assert "fitCanvas" not in _HTML_PAGE
    assert "toggle_wind_vis" in _HTML_PAGE and "btnWindVis" in _HTML_PAGE
    if shutil.which("node"):
        m = re.search(r"<script>(.*)</script>", _HTML_PAGE, re.S)
        assert m is not None
        js_path = Path(__file__).resolve().parent / "_tmp_scope_check.js"
        js_path.write_text(m.group(1), encoding="utf-8")
        try:
            rc = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
            assert rc.returncode == 0, rc.stderr
        finally:
            js_path.unlink(missing_ok=True)

    scope = LiveTelemetryScope(port=0)
    url = scope.start()
    try:
        scope.publish({"t": 0.02, "mode": "STAND", "depth_grid": sim.sensors.frame.depth_grid, "depth_pts": sim.sensors.frame.depth_pts_rel})
        with urllib.request.urlopen(f"{url}/history", timeout=3.0) as resp:
            assert resp.status == 200
    finally:
        scope.stop()


def test_stage4_gimbal_demo_stand_and_controls() -> None:
    sim = Stage4CliffSim(world="gimbal")
    assert sim._world_mode == "gimbal"
    assert sim._phase == "AIR_FLIGHT"

    # 1. Flapping & banking right on the gimbal stand keeps (X, Y, Z) pinned while tilting roll/tail
    for _ in range(1500):
        t = sim.step(cmd_throttle=0.85, cmd_turn=+0.80, ridge_wind_mps=5.5, aero_div=4, skip_wingspan=True)
    t_bank = sim.step(cmd_throttle=0.85, cmd_turn=+0.80, ridge_wind_mps=5.5)
    pos_err = float(np.linalg.norm(sim.data.qpos[0:3] - np.array([0.0, 0.0, 0.85])))
    assert pos_err < 0.015
    assert t_bank.mode == "AIR_FLAP"
    assert t_bank.flap_hz > 3.0
    assert t_bank.roll_deg > 6.0
    assert t_bank.tail_roll_deg > 10.0
    assert t_bank.pin_err_mm < 0.50

    # 2. Swoop [D] folds wings to ~50%, stops flapping, and pitches nose down on the gimbal
    sim.set_swoop_request(True)
    for _ in range(1200):
        sim.step(cmd_throttle=0.85, cmd_turn=0.0, ridge_wind_mps=5.5, aero_div=4, skip_wingspan=True)
    t_swoop = sim.step(cmd_throttle=0.85, cmd_turn=0.0, ridge_wind_mps=5.5)
    pos_err_sw = float(np.linalg.norm(sim.data.qpos[0:3] - np.array([0.0, 0.0, 0.85])))
    assert pos_err_sw < 0.015
    assert t_swoop.mode == "AIR_SWOOP"
    assert t_swoop.fold_pct > 45.0
    assert t_swoop.pitch_deg < -12.0


def test_parts_inspector_catalog_highlight_and_server() -> None:
    import json as _json
    import urllib.request as _urllib_req
    from aquila_sim_v2.assembly.viewers.aero_overlay import apply_eagle_cover_appearance
    from aquila_sim_v2.assembly.viewers.run_parts_inspector import (
        PARTS_CATALOG,
        PartsInspectorServer,
        apply_part_highlight,
        draw_part_label_3d,
    )

    sim = Stage4CliffSim(world="gimbal")
    apply_eagle_cover_appearance(sim.model, "SKELETON", "GOLDEN")
    base_rgba = sim.model.geom_rgba.copy()
    scn = mujoco.MjvScene(sim.model, maxgeom=200)

    # Every catalog entry maps to valid geoms + anchor geom and highlights/clears cleanly
    for part in PARTS_CATALOG:
        anchor_gid, label = apply_part_highlight(sim.model, base_rgba, part.id)
        assert anchor_gid >= 0
        assert label == part.label
        for gname in part.geoms:
            gid = mujoco.mj_name2id(sim.model, mujoco.mjtObj.mjOBJ_GEOM, gname)
            assert gid >= 0, f"Missing geom {gname} in {part.id}"
            assert float(sim.model.geom_rgba[gid, 0]) > 0.95
        scn.ngeom = 0
        draw_part_label_3d(scn, sim.data, anchor_gid, label)
        assert scn.ngeom == 1
        assert scn.geoms[0].label == label

    # Clearing highlight restores exact original RGBA
    gid_clr, lbl_clr = apply_part_highlight(sim.model, base_rgba, "")
    assert gid_clr == -1 and lbl_clr == ""
    assert np.allclose(sim.model.geom_rgba, base_rgba)

    # Standalone HTTP server serves HTML, /state, and queues select_part commands
    srv = PartsInspectorServer(port=0)
    url = srv.start()
    try:
        with _urllib_req.urlopen(f"{url}/", timeout=3.0) as resp:
            html = resp.read().decode("utf-8")
            assert "Parts Inspector" in html
            assert "X2830 Brushless Motors" in html
        with _urllib_req.urlopen(f"{url}/state", timeout=3.0) as resp:
            assert resp.status == 200
        req = _urllib_req.Request(
            f"{url}/cmd",
            data=_json.dumps({"cmd": "select_part", "value": "gears"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with _urllib_req.urlopen(req, timeout=3.0) as resp:
            assert resp.status == 200
        cmds = srv.pop_commands()
        assert cmds == [{"cmd": "select_part", "value": "gears"}]
    finally:
        srv.stop()
