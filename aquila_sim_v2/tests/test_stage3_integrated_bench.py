"""
Stage 3 Clean Lab Integrated Bird Gate Tests (`pytest`):
Verifies 0.950 kg mass budget, folded-wing upright standing + zero-cheat bipedal walking across the lab floor
with wings tucked at 0.37 m clear of legs, manual wing unfold/M-swoop verify, pure leg catapult jump ->
lab headwind breeze climb -> soaring & M-swoop glide, and intact 4-bar pins.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from aquila_sim_v2.assembly.physics.stage3_integrated_sim import Stage3IntegratedSim

INT_MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "integrated_bird"


def test_stage3_meshes_mass_and_folded_balance() -> None:
    for name in ("eagle_torso_chassis.obj", "eagle_head.obj", "eagle_beak.obj", "tail_gimbal_hub.obj", "tail_t_mid.obj"):
        p = INT_MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing Stage 3 mesh: {p}"

    sim = Stage3IntegratedSim()
    assert sim.total_mass_kg == pytest.approx(0.950, abs=0.025)

    # Stand stably upright with folded wings (~0.37 m width) and ZERO fake forces
    for _ in range(2400):
        tel = sim.step(cmd_throttle=0.0, cmd_turn=0.0, tunnel_wind_mps=0.0)
    assert tel.mode == "STAND"
    assert abs(tel.roll_deg) < 6.0
    assert abs(tel.pitch_deg) < 8.0
    assert tel.fold_pct >= 94.0
    assert tel.wingspan_m <= 0.45
    assert tel.pin_err_mm < 0.08


def test_stage3_combined_walk_with_folded_wings() -> None:
    sim = Stage3IntegratedSim()
    max_roll = 0.0
    max_pitch = 0.0

    # Walk -> Stop -> Resume Walk across flat lab floor for 7.5 s with ZERO fake aero/body forces
    for idx in range(15000):
        thr = 0.0 if (4000 <= idx < 5600) else 0.78
        tel = sim.step(cmd_throttle=thr, cmd_turn=0.0, tunnel_wind_mps=0.0)
        assert tel.mode in ("STAND", "WALK")
        max_roll = max(max_roll, abs(tel.roll_deg))
        max_pitch = max(max_pitch, abs(tel.pitch_deg))

    assert tel.pos_world[0] >= 0.75
    assert abs(tel.yaw_deg) < 12.0
    assert max_roll < 15.0
    assert max_pitch < 16.0
    assert tel.fold_pct >= 94.0

    # Active Left then Right turn steering on two feet (verifies swing-aim/stance-pivot hip_yaw + tail counterbalance)
    yaw_before = tel.yaw_deg
    for _ in range(3000):
        tel_l = sim.step(cmd_throttle=0.78, cmd_turn=-0.85, tunnel_wind_mps=0.0)
    assert tel_l.yaw_deg - yaw_before > 15.0

    yaw_mid = tel_l.yaw_deg
    for _ in range(4000):
        tel_r = sim.step(cmd_throttle=0.78, cmd_turn=+0.85, tunnel_wind_mps=0.0)
    assert tel_r.yaw_deg - yaw_mid < -15.0

    # Manual wing spread check on bench
    for _ in range(1400):
        tel_open = sim.step(cmd_throttle=0.0, fold_override=0.0)
    assert tel_open.wingspan_m >= 1.40


def test_stage3_jump_launch_breeze_climb_soar_and_mswoop() -> None:
    sim = Stage3IntegratedSim()
    for _ in range(400):
        sim.step(cmd_throttle=0.0, tunnel_wind_mps=8.5)

    # Catapult jump off RAVEN legs into 8.5 m/s lab breeze -> spread wings -> flap climb
    sim.trigger_jump()
    max_alt = 0.0
    max_pin = 0.0
    saw_flap = False
    for idx in range(3600):  # 1.8 s
        tel = sim.step(cmd_throttle=0.80, cmd_turn=0.0, cmd_pitch=+0.35, tunnel_wind_mps=8.5)
        max_alt = max(max_alt, tel.altitude_m)
        if tel.mode == "AIR_FLAP":
            saw_flap = True
        if idx > 800:
            max_pin = max(max_pin, tel.pin_err_mm)

    assert saw_flap
    assert max_alt > 0.55
    assert tel.wingspan_m > 1.25
    assert max_pin < 0.35

    # Stop throttling in fast airspeed -> transitions cleanly into curved AIR_SOAR & Climb/M-Swoop!
    for _ in range(1000):
        tel_soar = sim.step(cmd_throttle=0.05, cmd_pitch=0.0, tunnel_wind_mps=9.5)
    assert tel_soar.mode == "AIR_SOAR"
    assert tel_soar.flap_hz < 0.35
    assert 0.90 <= tel_soar.wingspan_m <= 1.48

    # Pressing [8] Climb (+0.75) from idle glide automatically speeds wing flap up (> 3.6 Hz) to climb!
    for _ in range(800):
        tel_cl = sim.step(cmd_throttle=0.0, cmd_pitch=+0.75, tunnel_wind_mps=9.0)
    assert tel_cl.mode == "AIR_FLAP"
    assert tel_cl.flap_hz > 3.6

    for _ in range(1000):
        tel_sw = sim.step(cmd_throttle=0.0, cmd_pitch=-0.75, tunnel_wind_mps=10.5)
    assert tel_sw.mode == "AIR_SWOOP"
    assert 0.90 <= tel_sw.wingspan_m <= 1.25

    # Coordinated Right Bank + Tail Roll/Yaw turn in breeze
    yaw_pre = tel_sw.yaw_deg
    max_turn_roll = 0.0
    max_tail_roll = 0.0
    for _ in range(1200):
        tel_turn = sim.step(cmd_throttle=0.65, cmd_turn=+0.85, cmd_pitch=+0.15, tunnel_wind_mps=9.5)
        max_turn_roll = max(max_turn_roll, tel_turn.roll_deg)
        max_tail_roll = max(max_tail_roll, float(sim.data.qpos[sim.q_tail_r]))
    assert max_turn_roll > 14.0
    assert tel_turn.roll_deg > 7.0
    assert tel_turn.yaw_deg - yaw_pre < -20.0
    assert max_tail_roll > 0.25
    assert np.all(np.isfinite(sim.data.qpos))
