"""
Milestone 1 Gate Tests (`pytest`):
Verifies involute 24:1 spur gear meshes, exact 24:1 transmission ratio,
symmetric 55.0 deg Grashof 4-bar wing stroke, < 0.25 mm closed-loop pin error,
and dual-motor L/R roll differential authority.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from aquila_sim_v2.assembly.cad.build_m1_drivetrain_cad import build_all_drivetrain_meshes, write_drivetrain_mjcf
from aquila_sim_v2.assembly.physics.powertrain_drive import DrivetrainSimulator

MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "drivetrain"


def test_m1_cad_and_mjcf_generated() -> None:
    expected = [
        "gear_12t_m05.obj",
        "gear_60t_m05.obj",
        "gear_10t_m08.obj",
        "gear_48t_m08.obj",
        "motor_stator_clean.obj",
        "motor_bell_clean.obj",
        "motor_shaft_4mm.obj",
        "crank_arm_21mm.obj",
        "conrod_65mm.obj",
        "rocker_spar_L.obj",
        "rocker_spar_R.obj",
    ]
    for name in expected:
        p = MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing CAD mesh: {p}"


def test_m1_24_to_1_gears_and_55deg_fourbar_stroke() -> None:
    sim = DrivetrainSimulator()
    # Run at 40% throttle for 1.5 s (3000 steps @ 2000 Hz -> > 4 full flap cycles!)
    min_l, max_l = +999.0, -999.0
    min_r, max_r = +999.0, -999.0
    max_pin_err_mm = 0.0
    for step_idx in range(3000):
        tel = sim.step(throttle=0.40, roll_diff=0.0, wing_load_nm=0.10)
        if step_idx > 400:  # Measure steady cycle amplitude & pin closure error
            min_l = min(min_l, tel.stroke_deg_l)
            max_l = max(max_l, tel.stroke_deg_l)
            min_r = min(min_r, tel.stroke_deg_r)
            max_r = max(max_r, tel.stroke_deg_r)
            max_pin_err_mm = max(max_pin_err_mm, tel.pin_err_mm_l, tel.pin_err_mm_r)

    q_mot_l = float(sim.data.qpos[sim.q_mot_l])
    q_lay_l = float(sim.data.qpos[sim.q_lay_l])
    q_crk_l = float(sim.data.qpos[sim.q_crk_l])

    # Must complete multiple full crank revolutions (> 4*pi rad)
    assert q_crk_l > 4.0 * math.pi
    # Exact Stage 1 (-5.0:1) & total (+24.0:1) gear ratios
    assert q_mot_l / (-q_lay_l) == pytest.approx(5.000, abs=0.02)
    assert q_mot_l / q_crk_l == pytest.approx(24.000, abs=0.05)

    # Wing spars sweep exact +/-27.5 deg (55.0 deg total stroke)
    amp_l = max_l - min_l
    amp_r = max_r - min_r
    assert amp_l == pytest.approx(55.0, abs=1.0)
    assert amp_r == pytest.approx(55.0, abs=1.0)
    assert max_l == pytest.approx(+27.5, abs=0.8)
    assert min_l == pytest.approx(-27.5, abs=0.8)

    # Closed-loop 4-bar Pin B constraint remains tight under full load
    assert max_pin_err_mm < 0.25


def test_m1_differential_roll_and_coast_down() -> None:
    sim = DrivetrainSimulator()
    # Apply differential roll (+0.15 right higher, left lower) for 0.8 s
    for _ in range(1600):
        tel = sim.step(throttle=0.50, roll_diff=0.15, wing_load_nm=0.15)
    assert tel.motor_r.rpm > tel.motor_l.rpm + 800.0
    assert tel.flap_hz_r > tel.flap_hz_l + 0.5

    # Cut throttle to 0 -> electrical amps drop to zero and crank coasts down over 1.0 s
    hz_before = tel.flap_hz_r
    for _ in range(2000):
        tel_cut = sim.step(throttle=0.0, roll_diff=0.0, wing_load_nm=0.15)
    assert tel_cut.motor_r.bus_current_a == 0.0
    assert tel_cut.flap_hz_r < hz_before * 0.5
