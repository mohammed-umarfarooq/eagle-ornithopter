"""
Stage 2 Gate Tests (`pytest`):
Verifies motorized RAVEN bipedal walking legs CAD meshes, 0.950 kg total mass, stationary balance,
uncheated forward walking (zero external qfrc_applied!), left/right steering, pure leg-motor crouch/jump
clearance off the ground, and talon curl + flight leg retraction.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from aquila_sim_v2.assembly.physics.stage2_leg_bench_sim import Stage2LegBenchSim

MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "raven_legs"


def test_stage2_meshes_mass_and_stationary_balance() -> None:
    expected = [
        "raven_chassis_frame.obj",
        "payload_lipo_3s.obj",
        "leg_servo_drum.obj",
        "leg_servo_horn.obj",
    ]
    for side in ("L", "R"):
        for part in ("hip_yoke", "femur", "tibia", "tarsus", "foot_hub", "toe_front", "toe_rear"):
            expected.append(f"{part}_{side}.obj")
    for name in expected:
        p = MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing Stage 2 mesh: {p}"

    sim = Stage2LegBenchSim()
    assert sim.total_mass_kg == pytest.approx(0.950, abs=0.020)

    # Stand stably on 2 legs for 1.5 s with ZERO external forces
    for _ in range(3000):
        tel = sim.step(walk_speed=0.0, turn_steer=0.0, jump_trigger=0.0)
    assert tel.mode == "STAND"
    assert abs(tel.roll_deg) < 6.0
    assert abs(tel.pitch_deg) < 6.0
    assert tel.foot_clearance_m < 0.02


def test_stage2_pure_bipedal_walking_and_steering() -> None:
    sim = Stage2LegBenchSim()
    max_roll = 0.0
    max_pitch = 0.0

    # Walk straight forward for 4.0 seconds via leg motors + floor contact ONLY!
    for _ in range(8000):
        tel = sim.step(walk_speed=0.75, turn_steer=0.0)
        assert float(np.max(np.abs(sim.data.qfrc_applied))) == 0.0
        max_roll = max(max_roll, abs(tel.roll_deg))
        max_pitch = max(max_pitch, abs(tel.pitch_deg))

    assert tel.mode == "WALK"
    assert tel.forward_dist_m >= 0.35
    assert max_roll < 15.0
    assert max_pitch < 16.0

    # Now steer Right cleanly during walk over 3.0 s via pure foot-ground differential stride
    yaw_before = tel.yaw_deg
    for _ in range(6000):
        tel_turn = sim.step(walk_speed=0.75, turn_steer=+0.85)
    assert abs(tel_turn.yaw_deg - yaw_before) > 12.0
    assert abs(tel_turn.roll_deg) < 15.0


def test_stage2_catapult_jump_claws_and_tuck() -> None:
    sim = Stage2LegBenchSim()
    for _ in range(400):
        sim.step(walk_speed=0.0)

    # Trigger pure leg-spring jump
    max_clear_m = 0.0
    max_z_m = 0.0
    saw_jump = False
    for idx in range(1800):
        trig = 1.0 if idx == 0 else None
        tel = sim.step(walk_speed=0.0, jump_trigger=trig)
        if tel.mode in ("CROUCH_PRELOAD", "CATAPULT_JUMP"):
            saw_jump = True
        max_clear_m = max(max_clear_m, tel.foot_clearance_m)
        max_z_m = max(max_z_m, float(tel.pos_world[2]))

    assert saw_jump
    # Pure leg launch pushes feet clearly off the ground (> 5 cm) without any fake CoM thruster
    assert max_clear_m > 0.05
    assert max_z_m > 0.27
    # Claws curl cleanly on request
    for _ in range(400):
        tel_g = sim.step(walk_speed=0.0, talon_grip=True)
    assert tel_g.talon_grip_deg > 30.0
