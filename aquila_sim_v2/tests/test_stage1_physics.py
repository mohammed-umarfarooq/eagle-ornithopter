"""Stage 1 Verification Gate: Specs Parity, 4-Bar Kinematics, Powertrain, Unsteady Aero, and 6-DOF Flight Tests."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest
import yaml

from aquila_sim_v2.core.kinematics import FourBarLinkage
from aquila_sim_v2.core.flight_controller import PilotCommand
from aquila_sim_v2.core.mujoco_sim import AquilaMuJoCoSimulator

SPECS_PATH = Path(__file__).resolve().parents[1] / "core" / "aquila_specs.yaml"


def test_audited_mass_budget_and_com_parity() -> None:
    with open(SPECS_PATH, "r", encoding="utf-8") as f:
        specs = yaml.safe_load(f)

    items = specs["mass_budget_items"]
    assert len(items) == 18

    total_mass_g = sum(item["mass_g"] for item in items)
    x_com = sum(item["mass_g"] * item["x_mm"] for item in items) / total_mass_g
    y_com = sum(item["mass_g"] * item["y_mm"] for item in items) / total_mass_g
    z_com = sum(item["mass_g"] * item["z_mm"] for item in items) / total_mass_g

    assert total_mass_g == pytest.approx(950.0, abs=0.05)
    assert x_com == pytest.approx(87.00, abs=0.05)
    assert y_com == pytest.approx(0.00, abs=0.01)
    assert z_com == pytest.approx(11.50, abs=0.05)

    np_mm = specs["airframe"]["neutral_point_x_ned_m"] * 1000.0
    mac_stated_mm = specs["wing"]["mac_stated_m"] * 1000.0
    sm = (np_mm - x_com) / mac_stated_mm
    assert sm == pytest.approx(0.1150, abs=0.001)


def test_grashof_four_bar_kinematics_and_derivatives() -> None:
    linkage = FourBarLinkage()
    thetas = np.linspace(0.0, 2.0 * math.pi, 720, endpoint=False)
    rocker_angles = []
    trans_angles = []

    for t2 in thetas:
        sol = linkage.solve(float(t2), omega2=20.0, alpha2=5.0)
        assert math.isfinite(sol.rocker_angle_rad)
        assert math.isfinite(sol.rocker_vel_rad_s)
        assert math.isfinite(sol.rocker_acc_rad_s2)
        rocker_angles.append(math.degrees(sol.rocker_angle_rad))
        trans_angles.append(math.degrees(sol.transmission_angle_rad))

    stroke = max(rocker_angles) - min(rocker_angles)
    assert stroke == pytest.approx(55.00, abs=0.05)
    assert min(rocker_angles) == pytest.approx(-27.50, abs=0.05)
    assert max(rocker_angles) == pytest.approx(27.50, abs=0.05)
    assert min(trans_angles) == pytest.approx(57.19, abs=0.05)

    # Verify analytical angular velocity & acceleration against central finite differences
    omega2 = 20.106
    alpha2 = 12.0
    eps = 1e-5
    t2 = 1.15
    s0 = linkage.solve(t2, omega2=omega2, alpha2=alpha2)
    sp = linkage.solve(t2 + omega2 * eps, omega2=omega2 + alpha2 * eps, alpha2=alpha2)
    sm = linkage.solve(t2 - omega2 * eps, omega2=omega2 - alpha2 * eps, alpha2=alpha2)

    fd_vel = (sp.rocker_angle_rad - sm.rocker_angle_rad) / (2.0 * eps)
    fd_acc = (sp.rocker_vel_rad_s - sm.rocker_vel_rad_s) / (2.0 * eps)
    assert s0.rocker_vel_rad_s == pytest.approx(fd_vel, rel=1e-4)
    assert s0.rocker_acc_rad_s2 == pytest.approx(fd_acc, rel=1e-3)


def test_powertrain_cruise_operating_point() -> None:
    sim = AquilaMuJoCoSimulator()
    sim.reset_airborne(airspeed_m_s=8.5, throttle=0.58)
    cmd = PilotCommand(throttle=0.58, mode="FBW_STAB", gear_deploy=False)

    freqs = []
    currents = []
    v_bus = []
    for i in range(1500):  # 3.0 s at 500 Hz
        snap = sim.step(cmd)
        if i > 500:
            freqs.append(snap.flap_freq_hz)
            currents.append(snap.current_l_a + snap.current_r_a)
            v_bus.append(snap.bus_voltage_v)

    mean_freq = float(np.mean(freqs))
    mean_curr = float(np.mean(currents))
    assert 2.4 <= mean_freq <= 4.3
    assert 1.5 <= mean_curr <= 12.0
    assert 10.0 <= float(np.mean(v_bus)) <= 12.6


def test_steady_flapping_cruise_lift_and_airspeed() -> None:
    sim = AquilaMuJoCoSimulator()
    sim.reset_airborne(pos_enu=(0.0, 0.0, 35.0), airspeed_m_s=8.5, pitch_deg=3.0, throttle=0.58)
    cmd = PilotCommand(throttle=0.58, mode="FBW_STAB", gear_deploy=False)

    lifts = []
    speeds = []
    for i in range(2500):  # 5.0 s flight
        snap = sim.step(cmd)
        if i >= 1000:
            lifts.append(snap.lift_n)
            speeds.append(snap.airspeed_m_s)

    mean_lift = float(np.mean(lifts))
    mean_speed = float(np.mean(speeds))
    assert 7.5 <= mean_lift <= 11.5
    assert 6.5 <= mean_speed <= 12.5
    assert snap.altitude_agl_m > 15.0


def test_unpowered_glide_and_thermal_soaring_climb() -> None:
    # 1. Unpowered glide in calm air
    sim_glide = AquilaMuJoCoSimulator()
    sim_glide.env.set_weather(wind_speed_m_s=0.0, turbulence=0.0, thermals_enabled=False)
    sim_glide.reset_airborne(pos_enu=(0.0, 0.0, 50.0), airspeed_m_s=9.0, pitch_deg=-2.0, throttle=0.0)
    cmd_glide = PilotCommand(throttle=0.0, glide_lock=True, feather_splay=1.0, tail_spread=0.6, mode="FBW_STAB")

    for _ in range(2000):  # 4.0 s glide
        snap_g = sim_glide.step(cmd_glide)
    assert snap_g.flap_freq_hz < 0.1
    assert 6.0 <= snap_g.airspeed_m_s <= 13.0
    assert snap_g.climb_rate_m_s < 0.2

    # 2. Thermal updraft climb in AUTO_SOAR inside thermal core (120, 60)
    sim_th = AquilaMuJoCoSimulator()
    sim_th.env.set_weather(wind_speed_m_s=0.0, turbulence=0.0, thermals_enabled=True)
    sim_th.reset_airborne(pos_enu=(120.0, 60.0, 60.0), airspeed_m_s=8.8, pitch_deg=1.0, throttle=0.0)
    cmd_soar = PilotCommand(throttle=0.0, mode="AUTO_SOAR")

    alt_start = 60.0
    for _ in range(2500):  # 5.0 s soaring inside thermal
        snap_t = sim_th.step(cmd_soar)
    assert snap_t.updraft_m_s > 1.0
    assert snap_t.pos_enu_m[2] > alt_start + 1.5


def test_runway_ground_contact_and_idle_stability() -> None:
    sim = AquilaMuJoCoSimulator()
    sim.reset_runway()
    cmd_idle = PilotCommand(throttle=0.0, glide_lock=True, gear_deploy=True, mode="MANUAL")

    for _ in range(1000):  # 2.0 s idle on runway
        snap = sim.step(cmd_idle)

    assert 0.0 <= snap.altitude_agl_m <= 0.35
    assert snap.airspeed_m_s < 0.25
    assert abs(snap.roll_deg) < 5.0


def test_flight_modes_morphing_and_cg_trim() -> None:
    # 1. STOOP_PERCH dive (wing fold) + flare + gear deploy near ground
    sim = AquilaMuJoCoSimulator()
    sim.env.set_weather(wind_speed_m_s=0.0, turbulence=0.0, thermals_enabled=False)
    sim.reset_airborne(pos_enu=(0.0, 0.0, 12.0), airspeed_m_s=9.5, pitch_deg=-5.0, throttle=0.0)
    cmd_stoop = PilotCommand(mode="STOOP_PERCH", alula_mode="auto", gear_deploy=False)

    folded_high = False
    flared_low = False
    for _ in range(1200):  # 2.4 s stoop
        snap = sim.step(cmd_stoop)
        if snap.altitude_agl_m > 5.0 and snap.wing_fold > 0.7:
            folded_high = True
        if snap.altitude_agl_m <= 4.0 and snap.gear_deploy > 0.2 and snap.tail_spread > 0.9:
            flared_low = True
    assert folded_high
    assert flared_low or snap.altitude_agl_m > 4.0

    # 2. Differential split + active twist + sliding CG rail response
    sim2 = AquilaMuJoCoSimulator()
    sim2.reset_airborne(pos_enu=(0.0, 0.0, 40.0), airspeed_m_s=8.5, pitch_deg=2.0, throttle=0.58)
    cmd_bank = PilotCommand(throttle=0.58, diff_split=0.75, cg_slide_mm=15.0, mode="FBW_STAB")
    for _ in range(750):  # 1.5 s roll maneuver
        snap2 = sim2.step(cmd_bank)
    assert snap2.roll_deg > 10.0
    assert snap2.cg_slide_m == pytest.approx(0.015, abs=5e-4)
    assert math.isfinite(snap2.lift_n) and math.isfinite(snap2.airspeed_m_s)


def test_flight_modes_morphing_and_cg_shift() -> None:
    # 1. MANUAL differential roll + forward CG slide + wing fold + tail spread
    sim = AquilaMuJoCoSimulator()
    sim.env.set_weather(wind_speed_m_s=0.0, turbulence=0.0, thermals_enabled=False)
    sim.reset_airborne(pos_enu=(0.0, 0.0, 45.0), airspeed_m_s=8.8, pitch_deg=1.0, throttle=0.58)
    cmd_roll = PilotCommand(
        throttle=0.58,
        diff_split=0.75,
        wing_fold=0.35,
        tail_spread=0.80,
        cg_slide_mm=20.0,
        mode="MANUAL",
    )
    for _ in range(500):  # 1.0 s
        snap_r = sim.step(cmd_roll)
    assert snap_r.roll_deg > 5.0
    assert snap_r.cg_slide_m == pytest.approx(0.020, abs=5e-4)
    assert snap_r.wing_fold == pytest.approx(0.35, abs=1e-4)

    # 2. STOOP_PERCH mode: high-speed folded dive above 4 m, flare + alula + gear below 4 m
    sim_st = AquilaMuJoCoSimulator()
    sim_st.env.set_weather(wind_speed_m_s=0.0, turbulence=0.0, thermals_enabled=False)
    sim_st.reset_airborne(pos_enu=(0.0, 0.0, 18.0), airspeed_m_s=9.5, pitch_deg=-5.0, throttle=0.0)
    cmd_stoop = PilotCommand(throttle=0.0, mode="STOOP_PERCH")
    for _ in range(300):  # 0.6 s dive above 4m
        snap_dive = sim_st.step(cmd_stoop)
    assert snap_dive.wing_fold > 0.7
    assert snap_dive.pitch_deg < -3.0

    # Place near perch flare height (2.8 m AGL) and verify flare response
    sim_st.reset_airborne(pos_enu=(0.0, 0.0, 2.8), airspeed_m_s=10.0, pitch_deg=-4.0, throttle=0.0)
    for _ in range(250):  # 0.5 s flare
        snap_flare = sim_st.step(cmd_stoop)
    assert snap_flare.tail_spread == pytest.approx(1.0, abs=0.05)
    assert snap_flare.alula_deploy == pytest.approx(1.0, abs=0.05)
    assert snap_flare.gear_deploy > 0.2


def test_hfield_mountain_collision_and_gear_height() -> None:
    # 1. Drop directly over alpine ridge (x=0, y=260 where hill height ~ 26m): must stop on <hfield>, never pass through!
    sim = AquilaMuJoCoSimulator()
    sim.env.set_weather(wind_speed_m_s=0.0, turbulence=0.0, thermals_enabled=False)
    h_ridge = sim.env.terrain_height_m(0.0, 260.0)
    assert h_ridge > 20.0
    sim.reset_airborne(pos_enu=(0.0, 260.0, h_ridge + 1.2), airspeed_m_s=2.0, pitch_deg=-5.0, throttle=0.0)
    cmd_drop = PilotCommand(throttle=0.0, glide_lock=True, gear_deploy=True, mode="MANUAL")
    for _ in range(750):  # 1.5 s drop + settle on hillside
        snap = sim.step(cmd_drop)
    assert snap.pos_enu_m[2] >= h_ridge - 0.15

    # 2. Verify retracting talon legs physically lowers fuselage onto belly keel vs gear-down stance
    sim_g = AquilaMuJoCoSimulator()
    sim_g.reset_runway()
    for _ in range(400):
        snap_down = sim_g.step(PilotCommand(throttle=0.0, glide_lock=True, gear_deploy=True, mode="MANUAL"))
    for _ in range(600):
        snap_up = sim_g.step(PilotCommand(throttle=0.0, glide_lock=True, gear_deploy=False, mode="MANUAL"))
    assert snap_down.pos_enu_m[2] > snap_up.pos_enu_m[2] + 0.035
