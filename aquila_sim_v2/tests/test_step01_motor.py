"""
Step 1 Gate Tests (`pytest`): Verifies Sunnysky X2830-1000KV Motor CAD meshes,
no-load Kv/RPM accuracy, loaded mechanical power & efficiency, and clean coast-down.
"""
from __future__ import annotations

import math
from pathlib import Path

import pytest

from aquila_sim_v2.assembly.step01_motor.motor_sim import MotorBenchSimulator

MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "motor"


def test_step01_cad_meshes_present() -> None:
    expected = [
        "bench_stand.obj",
        "alu_mount.obj",
        "copper_stator.obj",
        "rotor_bell.obj",
        "rotor_marker.obj",
        "motor_shaft.obj",
    ]
    for name in expected:
        p = MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing or empty CAD mesh: {p}"


def test_step01_no_load_kv_speed_and_coast_down() -> None:
    sim = MotorBenchSimulator()
    # Spin up at 50% throttle (no load) for 0.8 s @ 2000 Hz
    for _ in range(1600):
        tel = sim.step(throttle=0.50, brake_load_nm=0.0)

    # Ideal no-load RPM = Kv * (V_cmd - I0 * Rm) ~ 1000 * (0.5 * 12.18 - 0.6 * 0.085) ~ 6039 RPM
    expected_rpm = sim.motor.kv * (0.50 * tel.bus_voltage_v - sim.motor.i0 * sim.motor.rm)
    assert tel.rpm == pytest.approx(expected_rpm, rel=0.03)
    assert tel.phase_current_a == pytest.approx(sim.motor.i0, abs=0.25)
    assert tel.mech_power_w < 1.5  # Unloaded steady motor transfers ~0 W external shaft work

    # Cut throttle to 0% -> ESC disables, bus draw goes to 0 A, rotor coasts down cleanly
    rpm_before = tel.rpm
    for _ in range(1000):
        tel_coast = sim.step(throttle=0.0, brake_load_nm=0.0)
    assert tel_coast.bus_current_a == 0.0
    assert tel_coast.elec_power_w == 0.0
    assert tel_coast.rpm < rpm_before - 500.0
    assert tel_coast.rpm >= 0.0


def test_step01_loaded_mechanical_power_and_efficiency() -> None:
    sim = MotorBenchSimulator()
    # Run at 75% throttle under realistic 0.060 N*m flapping torque load
    load_nm = 0.060
    for _ in range(2000):  # 1.0 s @ 2000 Hz
        tel = sim.step(throttle=0.75, brake_load_nm=load_nm)

    # Must NOT suffer the old 0.0 W Mech Power bug!
    expected_mech_w = load_nm * tel.omega_rad_s
    assert tel.rpm > 5000.0
    assert tel.phase_current_a > 6.0  # I ~ load / Kt + I0 = 0.06/0.00955 + 0.6 ~ 6.88 A
    assert tel.mech_power_w == pytest.approx(expected_mech_w, rel=0.04)
    assert tel.elec_power_w > tel.mech_power_w
    assert 0.65 < tel.efficiency < 0.92
    assert math.isfinite(tel.temp_c) and tel.temp_c >= 25.0
