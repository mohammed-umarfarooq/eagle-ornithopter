"""
Step 1 MuJoCo Simulation Wrapper: Couples `motor_bench.xml` with `SunnyskyX2830Motor` at 2000 Hz.
"""
from __future__ import annotations

import math
from pathlib import Path

import mujoco

from .motor_model import MotorTelemetry, SunnyskyX2830Motor, load_assembly_specs


class MotorBenchSimulator:
    """Runs the single Sunnysky X2830-1000KV motor inside MuJoCo with optional dyno brake load."""

    def __init__(self, mjcf_path: Path | None = None) -> None:
        here = Path(__file__).resolve().parent
        self.mjcf_path = mjcf_path or (here / "motor_bench.xml")
        self.specs = load_assembly_specs()
        self.model = mujoco.MjModel.from_xml_path(str(self.mjcf_path))
        self.data = mujoco.MjData(self.model)
        self.dt = float(self.model.opt.timestep)

        self.j_rotor = mujoco.mj_name2id(self.model, mujoco.mjtObj.mjOBJ_JOINT, "motor_rotor_joint")
        self.qpos_adr = int(self.model.jnt_qposadr[self.j_rotor])
        self.dof_adr = int(self.model.jnt_dofadr[self.j_rotor])

        self.motor = SunnyskyX2830Motor(self.specs)
        self.reset()

    def reset(self) -> None:
        mujoco.mj_resetData(self.model, self.data)
        self.motor.reset()
        mujoco.mj_forward(self.model, self.data)

    @property
    def angle_rad(self) -> float:
        return float(self.data.qpos[self.qpos_adr])

    @property
    def omega_rad_s(self) -> float:
        return float(self.data.qvel[self.dof_adr])

    def step(self, throttle: float, brake_load_nm: float = 0.0) -> MotorTelemetry:
        omega = self.omega_rad_s
        load_mag = max(0.0, float(brake_load_nm))
        # Smoothly resist motion only while spinning (Coulomb-style dyno brake)
        tau_brake = -load_mag * math.tanh(omega / 15.0)
        tel = self.motor.step(
            throttle=throttle,
            omega_rad_s=omega,
            external_load_nm=-tau_brake,
            dt=self.dt,
        )
        self.data.ctrl[0] = tel.torque_net_nm
        self.data.ctrl[1] = tau_brake
        mujoco.mj_step(self.model, self.data)
        return tel
