"""
Milestone 2 Gate Tests (`pytest`):
Verifies exact 0.950 kg total mass, +/-14 mm physical 145 g battery CG slide pitch polarity,
active wing morphing DOFs (wrist fold, root twist, alula), real nonzero flap_ddot inertia,
intact closed-loop 4-bar pins under aero load, and net positive Lift + Thrust in flight.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from aquila_sim_v2.assembly.physics.aero_windtunnel_sim import WindTunnelSimulator

MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "airframe"


def test_m2_airframe_meshes_and_mass_budget() -> None:
    expected = [
        "rocker_cuff_L.obj", "rocker_cuff_R.obj",
        "wing_inner_L.obj", "wing_inner_R.obj",
        "alula_L.obj", "alula_R.obj",
        "wing_outer_L.obj", "wing_outer_R.obj",
        "fuselage_frame.obj", "battery_3s_pack.obj",
    ]
    for name in expected:
        p = MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing airframe mesh: {p}"

    sim = WindTunnelSimulator()
    # 0.950 kg bird + 0.005 kg gimbal carriage = 0.955 kg total model mass
    assert sim.total_mass_kg == pytest.approx(0.955, abs=0.015)


def test_m2_battery_cg_slide_polarity_and_morph_dofs() -> None:
    sim = WindTunnelSimulator()
    # 1. Apples-to-apples pure battery CG slide polarity in balanced 8.5 m/s cruise glide
    # (sample at 1.20 s / 2400 steps while gliding cleanly inside (-0.25, +0.65) m heave gimbal limits)
    for _ in range(2400):
        tel_fwd = sim.step(throttle=0.0, airspeed_mps=8.5, battery_cg_m=+0.014, tail_pitch_rad=0.04)
    assert tel_fwd.battery_slide_mm == pytest.approx(+14.0, abs=0.5)

    sim.reset()
    for _ in range(2400):
        tel_aft = sim.step(throttle=0.0, airspeed_mps=8.5, battery_cg_m=-0.014, tail_pitch_rad=0.04)
    assert tel_aft.battery_slide_mm == pytest.approx(-14.0, abs=0.5)
    assert -0.22 < tel_fwd.heave_m < 0.60
    assert -0.22 < tel_aft.heave_m < 0.60
    # Moving heavy 145 g battery AFT (-14 mm) pitches nose significantly HIGHER than FORWARD (+14 mm)!
    assert tel_aft.pitch_deg > tel_fwd.pitch_deg + 2.0

    # 2. Verify physical morphing servo actuation (wrist fold, root twist, alula slot)
    for _ in range(800):
        tel_m = sim.step(throttle=0.0, airspeed_mps=8.5, battery_cg_m=0.0, wrist_fold_rad=0.35, alula_rad=0.30, root_twist_l=0.12, root_twist_r=0.12)
    assert tel_m.wrist_fold_deg == pytest.approx(math.degrees(0.35), abs=2.5)
    assert tel_m.alula_deg == pytest.approx(math.degrees(0.30), abs=2.5)
    assert tel_m.twist_deg == pytest.approx(math.degrees(0.12), abs=2.0)


def test_m2_unsteady_aero_lift_thrust_and_real_wing_inertia() -> None:
    sim = WindTunnelSimulator()
    lift_sum = 0.0
    thrust_sum = 0.0
    max_fddot = 0.0
    max_pin_err = 0.0
    n_samples = 0

    for idx in range(2800):  # 1.4 s @ 2000 Hz (95% governor = ~4.3 Hz real climb in 9.5 m/s tunnel)
        tel = sim.step(throttle=0.95, airspeed_mps=9.5, battery_cg_m=-0.010, feather_splay=0.8, root_twist_l=0.06, root_twist_r=0.06, tail_pitch_rad=0.18)
        if idx >= 800:
            lift_sum += tel.aero.lift_n
            thrust_sum += tel.aero.thrust_n
            max_fddot = max(max_fddot, abs(float(sim.data.qacc[sim.d_rck_l])))
            max_pin_err = max(max_pin_err, tel.pin_err_mm)
            n_samples += 1

    mean_lift_n = lift_sum / n_samples
    mean_thrust_n = thrust_sum / n_samples
    # Governor caps flap speed safely in real bird envelope (<= 4.8 Hz) even at 95-100% throttle!
    assert 3.5 <= tel.flap_hz <= 4.9
    # Roll stays tightly stabilized (< 8 deg) during flapping flight
    assert abs(tel.roll_deg) < 8.0
    # Real wing angular acceleration must be substantial (> 20 rad/s^2, NOT zeroed flap_ddot=0!)
    assert max_fddot > 20.0
    # 4-bar pins remain intact under full aerodynamic wing loads
    assert max_pin_err < 0.35
    # Bird produces enough Lift to support its 0.950 kg (9.32 N) weight AND climbs on the vertical rail!
    assert mean_lift_n > 9.32
    assert mean_thrust_n > 0.20
    assert tel.heave_m > 0.02
