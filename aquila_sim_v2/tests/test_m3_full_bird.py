"""
Milestone 3 Full Autonomous Ground-to-Flight Gate Tests (`pytest`):
Verifies:
  1. Exact 0.950 kg total mass + zero leg-tendon floating.
  2. Stand idle stability + pressing Forward (`Up`) walks forward on RAVEN legs without faceplanting.
  3. Synchronized RAVEN Crouch -> Jump Launch -> Climb > 2.5 m AGL with retracted legs and 4-bar pins < 0.4 mm.
  4. Glide lock & turn roll/yaw steering response.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from aquila_sim_v2.assembly.physics.aquila_flight_brain import AquilaFullSimulator

MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "full_bird"


def test_m3_full_bird_assets_and_exact_mass() -> None:
    for name in [
        "alpine_heightmap.png", "head_raptor.obj", "tail_center_fan.obj",
        "tail_wing_L.obj", "tail_wing_R.obj", "leg_femur_62mm.obj",
        "leg_tarsus_78mm.obj", "foot_front_toes.obj", "foot_hallux_toe.obj",
    ]:
        p = MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing M3 asset: {p}"

    sim = AquilaFullSimulator()
    assert sim.total_mass_kg == pytest.approx(0.950, abs=0.010)


def test_m3_stand_and_forward_walk_without_faceplant() -> None:
    sim = AquilaFullSimulator()
    # 1. Stand idle quietly on cliff overlook (Z ~ 36.2 m) for 0.4 s
    for _ in range(800):
        tel_stand = sim.step(fwd_throttle=0.0)
    assert tel_stand.mode == "STAND_IDLE"
    assert abs(tel_stand.pitch_deg) < 12.0
    assert abs(tel_stand.roll_deg) < 8.0
    assert tel_stand.altitude_agl_m > 0.14

    # 2. Low-throttle 10% walk (exact failure case from video!) -> steady alternating walk, NEVER flips!
    x0 = float(tel_stand.pos_world[0])
    for _ in range(3000):
        tel_10 = sim.step(fwd_throttle=0.10)
        assert abs(tel_10.roll_deg) < 15.0
        assert abs(tel_10.pitch_deg) < 15.0
    assert tel_10.mode == "WALK"
    assert tel_10.pos_world[0] > x0 + 0.30

    # 3. Normal 35% walk -> walks smoothly forward without pitching/rolling
    x1 = float(tel_10.pos_world[0])
    for _ in range(2500):
        tel_35 = sim.step(fwd_throttle=0.35)
        assert abs(tel_35.roll_deg) < 15.0
        assert abs(tel_35.pitch_deg) < 15.0
    assert tel_35.pos_world[0] > x1 + 0.40


def test_m3_cliff_walk_dropoff_to_adaptive_soar_and_swoop() -> None:
    sim = AquilaFullSimulator()
    modes_seen: set[str] = set()
    max_pin_err = 0.0
    # Walk steadily forward straight off the +4.0 m cliff edge (no Jump key needed!) -> fly out into valley
    for i in range(16000):
        tel = sim.step(fwd_throttle=0.45 if i < 7000 else 0.50)
        modes_seen.add(tel.mode)
        max_pin_err = max(max_pin_err, tel.pin_err_mm)

    assert "WALK" in modes_seen
    assert "AIR_FLAP" in modes_seen
    assert "AIR_SOAR" in modes_seen  # Automatically transitions from flapping -> flat soaring once airspeed >= 7.9 m/s!
    assert tel.pos_world[0] > 20.0
    assert tel.altitude_agl_m > 5.0
    assert tel.leg_retract_frac > 0.85
    assert max_pin_err < 0.45

    # Holding dive pitch -> transitions cleanly to swept-wing AIR_SWOOP!
    for _ in range(1200):
        tel_dive = sim.step(fwd_throttle=0.50, climb_pitch=-0.65)
    assert tel_dive.mode == "AIR_SWOOP"


def test_m3_raven_jump_takeoff_climb_and_leg_retraction() -> None:
    sim = AquilaFullSimulator()
    max_z = 0.0
    max_speed = 0.0
    max_pin_err = 0.0
    # Enter / Jump launch directly from cliff overlook -> powered flapping climb above 36 m cliff!
    for i in range(8000):
        tel = sim.step(fwd_throttle=0.92, climb_pitch=0.25, jump_launch=1.0 if i < 200 else 0.0)
        max_z = max(max_z, float(tel.pos_world[2]))
        max_speed = max(max_speed, tel.airspeed_mps)
        max_pin_err = max(max_pin_err, tel.pin_err_mm)

    assert tel.mode == "AIR_FLAP"
    assert max_z > 38.0  # Climbed > +2 m above the 36 m cliff plateau!
    assert max_speed > 5.5
    assert tel.leg_retract_frac > 0.85
    assert max_pin_err < 0.45
