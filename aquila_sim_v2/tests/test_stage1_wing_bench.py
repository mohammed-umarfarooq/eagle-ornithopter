"""
Stage 1 Gate Tests (`pytest`):
Verifies all multi-piece folding wing & individual feather CAD meshes, open flight 1.50 m span,
smooth Z-fold actuation (`Open 1.50 m -> M-Swoop -> Compact Fold <= 0.46 m`), visible shoulder/elbow/wrist
and P6-P10 / S1-S4 tendon couplings with zero NaN or blowups, plus 3.4 Hz 4-bar flapping with open & M-swept wings.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from aquila_sim_v2.assembly.cad.build_stage1_wing_bench import PRIMARY_SPECS, SECONDARY_SPECS, TERTIAL_SPECS
from aquila_sim_v2.assembly.physics.stage1_wing_bench_sim import Stage1WingBenchSim

MESH_DIR = Path(__file__).resolve().parents[1] / "assembly" / "meshes" / "fold_wing"


def test_stage1_meshes_and_open_span() -> None:
    expected = [
        "wing_bench_chassis.obj",
        "fold_servo_body.obj",
        "fold_servo_horn.obj",
        "rocker_cuff_L.obj", "rocker_cuff_R.obj",
        "wing_root_hub_L.obj", "wing_root_hub_R.obj",
        "wing_humerus_L.obj", "wing_humerus_R.obj",
        "wing_forearm_L.obj", "wing_forearm_R.obj",
        "alula_L.obj", "alula_R.obj",
        "wing_hand_L.obj", "wing_hand_R.obj",
    ]
    for side in ("L", "R"):
        for fname, *_ in TERTIAL_SPECS + SECONDARY_SPECS + PRIMARY_SPECS:
            expected.append(f"feather_{fname}_{side}.obj")

    for name in expected:
        p = MESH_DIR / name
        assert p.exists() and p.stat().st_size > 200, f"Missing Stage 1 mesh: {p}"

    sim = Stage1WingBenchSim()
    tel = sim.step(throttle=0.0, fold_ratio=0.0)
    assert tel.fold_pct == pytest.approx(0.0, abs=0.5)
    assert tel.wingspan_m == pytest.approx(1.49, abs=0.025)
    assert tel.pin_err_mm < 0.05


def test_stage1_z_fold_and_feather_fan_coupling() -> None:
    sim = Stage1WingBenchSim()

    # 1. M-Swoop posture (48% fold)
    for _ in range(1200):
        tel_swoop = sim.step(throttle=0.0, fold_ratio=0.48, root_twist_rad=-0.06, alula_rad=0.15)
    assert tel_swoop.fold_pct == pytest.approx(48.0, abs=2.5)
    assert 0.90 <= tel_swoop.wingspan_m <= 1.25
    assert tel_swoop.elbow_fold_deg == pytest.approx(0.48 * 160.0, abs=4.0)
    assert tel_swoop.wrist_fold_deg == pytest.approx(0.48 * 166.0, abs=4.0)

    # 2. Full Compact Z-Fold (100% fold -> <= 0.46 m total width tucked against body!)
    for _ in range(1800):
        tel_fold = sim.step(throttle=0.0, fold_ratio=1.0, root_twist_rad=0.0, alula_rad=0.0)
    assert tel_fold.fold_pct == pytest.approx(100.0, abs=2.5)
    assert tel_fold.wingspan_m <= 0.46
    assert tel_fold.shoulder_sweep_deg == pytest.approx(82.0, abs=2.5)
    assert tel_fold.elbow_fold_deg == pytest.approx(160.0, abs=4.0)
    assert tel_fold.wrist_fold_deg == pytest.approx(166.0, abs=4.0)
    # P10 swings from -84 deg (open tip) -> -94 deg local; S5 swings from -22 deg -> +83 deg!
    assert tel_fold.p10_fan_deg == pytest.approx(-94.0, abs=3.0)
    assert tel_fold.s4_fan_deg == pytest.approx(+83.0, abs=4.0)
    assert np.all(np.isfinite(sim.data.qpos))
    assert np.all(np.isfinite(sim.data.qvel))

    # 3. Smooth re-opening back to full ~1.49 m horizontal soaring span
    for _ in range(1800):
        tel_open = sim.step(throttle=0.0, fold_ratio=0.0)
    assert tel_open.wingspan_m == pytest.approx(1.49, abs=0.03)


def test_stage1_4bar_flapping_while_open_and_mswoop() -> None:
    sim = Stage1WingBenchSim()

    # Flap Open Wings (~3.0-4.3 Hz)
    max_pin_open = 0.0
    for idx in range(2000):  # 1.0 s @ 2000 Hz
        tel_open = sim.step(throttle=0.75, fold_ratio=0.0)
        if idx > 600:
            max_pin_open = max(max_pin_open, tel_open.pin_err_mm)
    assert 2.5 <= tel_open.flap_hz <= 4.4
    assert max_pin_open < 0.30

    # Flap M-Swoop Wings (45% fold, active dynamic flapping without constraint blowup!)
    max_pin_swoop = 0.0
    for idx in range(1600):
        tel_sw = sim.step(throttle=0.75, fold_ratio=0.45, root_twist_rad=0.08)
        if idx > 400:
            max_pin_swoop = max(max_pin_swoop, tel_sw.pin_err_mm)
    assert 2.5 <= tel_sw.flap_hz <= 4.5
    assert max_pin_swoop < 0.30
    assert abs(tel_sw.twist_deg - math.degrees(0.08)) < 2.0
