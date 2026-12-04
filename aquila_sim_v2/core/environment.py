"""Atmospheric model (ISA), Dryden turbulence, steady wind shear, ridge lift, and 3D convective thermals."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ThermalCore:
    """Axisymmetric convective thermal updraft column with outer sink ring."""

    x_m: float
    y_m: float
    radius_m: float = 42.0
    max_updraft_m_s: float = 3.2
    top_alt_m: float = 350.0


class EnvironmentModel:
    """
    Computes local air density and 3D inertial wind vector [vx, vy, vz] (in MuJoCo ENU: +Z Up)
    at any aircraft position (x, y, z) and simulation time.
    """

    def __init__(
        self,
        seed: int = 42,
        cliff_world: bool = False,
        cliff_sheer: bool = False,
        flat_world: bool = False,
    ) -> None:
        self.rng = np.random.default_rng(seed)
        self.flat_world = bool(flat_world)
        self.cliff_world = False if self.flat_world else bool(cliff_world)
        self.cliff_sheer = False if self.flat_world else bool(cliff_sheer)
        # In cliff_world, a light -3.0 m/s breeze blows against the cliff slope (+X face -> upward ridge lift!)
        self.base_wind_enu = np.array([-3.0, 0.0, 0.0] if self.cliff_world else [0.0, 0.0, 0.0], dtype=float)
        self.turbulence_intensity = 0.0  # 0.0 = calm, 1.0 = moderate gusty
        self.thermals_enabled = not self.flat_world
        self.ridge_lift_enabled = not self.flat_world

        # Dryden turbulence state [u_g, v_g, w_g]
        self._turb_state = np.zeros(3, dtype=float)

        # Default valley & airfield thermal layout (reachable from runway & ridge)
        self.thermals: list[ThermalCore] = [
            ThermalCore(x_m=120.0, y_m=60.0, radius_m=58.0, max_updraft_m_s=3.4, top_alt_m=320.0),
            ThermalCore(x_m=-180.0, y_m=140.0, radius_m=55.0, max_updraft_m_s=2.8, top_alt_m=360.0),
            ThermalCore(x_m=60.0, y_m=-170.0, radius_m=50.0, max_updraft_m_s=3.1, top_alt_m=300.0),
        ]

    def set_weather(
        self,
        wind_speed_m_s: float = 0.0,
        wind_dir_deg: float = 0.0,
        turbulence: float = 0.0,
        thermals_enabled: bool = True,
    ) -> None:
        rad = math.radians(wind_dir_deg)
        self.base_wind_enu = np.array(
            [wind_speed_m_s * math.cos(rad), wind_speed_m_s * math.sin(rad), 0.0], dtype=float
        )
        self.turbulence_intensity = max(0.0, min(2.0, turbulence))
        self.thermals_enabled = thermals_enabled

    @staticmethod
    def air_density_isa(altitude_m: float) -> float:
        """International Standard Atmosphere density rho(h) in kg/m^3."""
        h = max(0.0, min(11000.0, altitude_m))
        t0 = 288.15
        lapse = 0.0065
        temp = t0 - lapse * h
        return 1.225 * ((temp / t0) ** 4.2561)

    @staticmethod
    def terrain_height_m(x_m: float, y_m: float) -> float:
        """
        Deterministic runway + alpine valley/ridge heightmap matching the Stage 3 3D terrain.
        Flat runway strip near origin (|x| < 180, |y| < 22), rising smoothly into foothills/ridges.
        """
        r_runway = max(0.0, abs(y_m) - 18.0)
        x_pad = max(0.0, abs(x_m) - 210.0)
        blend = min(1.0, math.hypot(r_runway / 45.0, x_pad / 75.0))
        ridge = (
            26.0 * math.exp(-((y_m - 260.0) / 140.0) ** 2)
            + 18.0 * math.sin(0.008 * x_m) * math.cos(0.007 * y_m)
            + 14.0 * math.exp(-((x_m + 300.0) / 170.0) ** 2)
        )
        return max(0.0, blend * max(0.0, ridge))

    @staticmethod
    def cliff_valley_height_m(x_m: float, y_m: float) -> float:
        """
        Milestone 3 Alpine Cliff Launch & Valley world:
          - Solid flat cliff deck (-30<=x<=4, |y|<=12) sits at Z=36.0 m; underlying hfield dips 0.6 m below it
          - Steep cliff wall drops from X = +4 m down into broad Z = 0 m valley floor (X = +28..+240 m)
          - Distant perimeter mountains reach 45.0 m cleanly so 8-bit PNG max == 255 (exact 1:1 scaling).
        """
        if -30.0 <= x_m <= 4.0 and abs(y_m) <= 12.0:
            return 35.4
        # Smooth cliff wall plunging from 35.4 m (X<=4) to 0 m (X>=22) across the overlook ridge
        cliff_t = 1.0 / (1.0 + math.exp(0.32 * (x_m - 10.0)))
        lateral_fade = math.exp(-max(0.0, abs(y_m) - 24.0) / 38.0)
        plateau = 35.4 * cliff_t * lateral_fade

        # Rolling distant Alpine mountains around perimeter of the valley floor (peaks hit 45.0 m)
        valley_clear = min(1.0, max(0.0, (x_m - 26.0) / 16.0))
        r_far = math.hypot(max(0.0, abs(y_m) - 70.0) / 80.0, max(0.0, x_m - 250.0) / 90.0)
        hills = min(1.0, r_far) * (
            35.0 + 10.0 * math.sin(0.012 * x_m) * math.cos(0.010 * y_m)
        ) * valley_clear
        return max(0.0, max(plateau, hills))

    @staticmethod
    def stage4_sheer_valley_height_m(x_m: float, y_m: float) -> float:
        """
        Stage 4 Spawn-Cliff-Only Plain World:
          - Sheer vertical cliff block (-30<=x<=+4, |y|<=12) sits flush at Z=36.0 m.
          - All surrounding terrain outside the spawn cliff block is pure plain flat land at Z=0.0 m
            (zero perimeter hills or mountains).
        """
        if -30.0 <= x_m <= 4.0 and abs(y_m) <= 12.0:
            return 36.0
        return 0.0

    def surface_height_m(self, x_m: float, y_m: float) -> float:
        if self.flat_world:
            return 0.0
        if self.cliff_sheer:
            if -30.0 <= x_m <= 4.0 and abs(y_m) <= 12.0:
                return 36.0
            return self.stage4_sheer_valley_height_m(x_m, y_m)
        if self.cliff_world:
            if -30.0 <= x_m <= 4.0 and abs(y_m) <= 12.0:
                return 36.0
            return self.cliff_valley_height_m(x_m, y_m)
        return self.terrain_height_m(x_m, y_m)

    @classmethod
    def build_hfield_matrix(cls, half_extent_m: float = 550.0, n_grid: int = 257, z_max_m: float = 45.0) -> np.ndarray:
        """
        Generate normalized [0..1] MuJoCo <hfield> elevation matrix matching terrain_height_m(x, y) 1:1.
        Row index corresponds to +Y North (-half_extent .. +half_extent),
        Col index corresponds to +X East (-half_extent .. +half_extent).
        """
        xs = np.linspace(-half_extent_m, half_extent_m, n_grid)
        ys = np.linspace(-half_extent_m, half_extent_m, n_grid)
        hfield = np.zeros((n_grid, n_grid), dtype=np.float32)
        for iy, y in enumerate(ys):
            for ix, x in enumerate(xs):
                hfield[iy, ix] = min(1.0, max(0.0, cls.terrain_height_m(float(x), float(y)) / z_max_m))
        return hfield.reshape(-1)

    def step_turbulence(self, airspeed_m_s: float, dt: float) -> None:
        if self.turbulence_intensity <= 1e-4:
            self._turb_state *= 0.9
            return
        v = max(airspeed_m_s, 4.0)
        l_u = 60.0
        sigma = 0.85 * self.turbulence_intensity
        tau = l_u / v
        alpha = math.exp(-dt / max(tau, 1e-3))
        noise = self.rng.normal(0.0, 1.0, size=3)
        self._turb_state = alpha * self._turb_state + sigma * math.sqrt(max(0.0, 1.0 - alpha * alpha)) * noise

    def wind_velocity_enu(self, pos_enu: np.ndarray) -> np.ndarray:
        """Return ambient air velocity vector [vx, vy, vz] in ENU world frame."""
        x, y, z = float(pos_enu[0]), float(pos_enu[1]), float(pos_enu[2])
        agl = max(0.0, z - self.surface_height_m(x, y))

        # Logarithmic/power boundary layer shear near ground
        shear = min(1.0, max(0.25, (agl / 12.0) ** 0.18))
        wind = self.base_wind_enu * shear + self._turb_state

        # Thermal updrafts (Gaussian core minus slight outer ring downdraft)
        if self.thermals_enabled and z < 360.0:
            height_fade = math.sin(math.pi * min(1.0, max(0.05, z / 340.0)))
            for th in self.thermals:
                if z > th.top_alt_m:
                    continue
                r2 = ((x - th.x_m) ** 2 + (y - th.y_m) ** 2) / (th.radius_m ** 2)
                if r2 < 4.5:
                    w_th = th.max_updraft_m_s * height_fade * (1.0 - 0.35 * r2) * math.exp(-r2)
                    wind[2] += w_th

        # Orographic ridge lift from wind blowing up terrain slope
        if self.ridge_lift_enabled and np.linalg.norm(self.base_wind_enu[:2]) > 0.5 and agl < 120.0:
            eps = 2.0
            dh_dx = (self.surface_height_m(x + eps, y) - self.surface_height_m(x - eps, y)) / (2.0 * eps)
            dh_dy = (self.surface_height_m(x, y + eps) - self.surface_height_m(x, y - eps)) / (2.0 * eps)
            slope_up = wind[0] * dh_dx + wind[1] * dh_dy
            wind[2] += max(-0.5, min(2.8, slope_up * math.exp(-agl / 55.0)))

        return wind
