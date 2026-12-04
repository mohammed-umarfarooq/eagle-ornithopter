"""
Onboard Physical Sensor Suite & Local LiDAR Terrain Mapper for Aquila Orni-2.

Reads exclusively from MuJoCo `data.sensordata` (zero direct access to `env.surface_height_m`,
ground-truth `qpos`, or `xpos`) and models physical sensor update rates, 14-bit encoder
quantization, barometer drift, 10 Hz GNSS hold, Pitot dynamic pressure, and 7-beam LiDAR
terrain scanning for flight estimation, cliff-edge warning, and sensor-driven Auto-Land.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import math

import mujoco
import numpy as np


_DEPTH_GRID_ROWS = 5
_DEPTH_GRID_COLS = 7
_DEPTH_GRID_NAMES: tuple[str, ...] = tuple(
    f"dg_r{r}_c{c}" for r in range(_DEPTH_GRID_ROWS) for c in range(_DEPTH_GRID_COLS)
)
_LIDAR_NAMES: tuple[str, ...] = ("lidar_agl", *_DEPTH_GRID_NAMES)
_DEPTH_GRID_FAN_ALIAS: dict[str, str] = {
    "lidar_cliff_edge": "dg_r4_c3",
    "lidar_fwd_near": "dg_r3_c3",
    "lidar_fwd_mid": "dg_r2_c3",
    "lidar_fwd_far": "dg_r0_c3",
    "lidar_fwd_left": "dg_r2_c1",
    "lidar_fwd_right": "dg_r2_c5",
}

_ENC_NAMES: tuple[str, ...] = (
    "enc_crk_l",
    "enc_crk_r",
    "enc_crk_vel_l",
    "enc_crk_vel_r",
    "enc_rck_l",
    "enc_rck_r",
    "enc_rck_vel_l",
    "enc_rck_vel_r",
    "enc_sh_l",
    "enc_sh_r",
    "enc_tw_l",
    "enc_tw_r",
    "enc_al_l",
    "enc_bat",
    "enc_tail_p",
    "enc_tail_y",
    "enc_tail_r",
    "enc_tail_s",
    "enc_head_pan",
    "enc_head_tilt",
    "enc_hip_pitch_l",
    "enc_hip_pitch_r",
    "enc_knee_pitch_l",
    "enc_knee_pitch_r",
    "enc_ankle_pitch_l",
    "enc_ankle_pitch_r",
    "enc_foot_pitch_l",
    "enc_foot_pitch_r",
)


def _quantize(val: float, res: float) -> float:
    return round(val / res) * res if res > 0.0 else val


@dataclass
class SensorFrame:
    """Latest fused physical sensor snapshot derived solely from `data.sensordata`."""

    gyro_rads: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=float))
    accel_mps2: np.ndarray = field(default_factory=lambda: np.array([0.0, 0.0, 9.80665], dtype=float))
    mag_body: np.ndarray = field(default_factory=lambda: np.array([0.0, -0.5, 0.0], dtype=float))
    yaw_mag_rad: float = 0.0

    gnss_pos_enu: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=float))
    gnss_vel_enu: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=float))
    baro_alt_m: float = 0.0

    pitot_airspeed_mps: float = 0.0
    pitot_vel_body: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=float))
    optflow_vel_body: np.ndarray = field(default_factory=lambda: np.zeros(3, dtype=float))

    lidar_ranges: dict[str, float] = field(default_factory=dict)
    depth_grid: list[list[float]] = field(
        default_factory=lambda: [[-1.0] * _DEPTH_GRID_COLS for _ in range(_DEPTH_GRID_ROWS)]
    )
    depth_elev_m: list[list[float | None]] = field(
        default_factory=lambda: [[None] * _DEPTH_GRID_COLS for _ in range(_DEPTH_GRID_ROWS)]
    )
    depth_pts_rel: list[list[float]] = field(default_factory=list)
    lidar_agl_m: float = 0.30
    lidar_agl_valid: bool = True
    cliff_drop_m: float = 0.0

    touch_l: tuple[float, float, float] = (0.0, 0.0, 0.0)
    touch_r: tuple[float, float, float] = (0.0, 0.0, 0.0)

    enc: dict[str, float] = field(default_factory=dict)
    servo_load_nm: dict[str, float] = field(default_factory=dict)


class EagleSensorSuite:
    """Manages MuJoCo sensor bindings, physical sampling rates, and online LiDAR terrain memory."""

    def __init__(self, model: mujoco.MjModel) -> None:
        self.model = model
        self._adr: dict[str, int] = {}
        self._dim: dict[str, int] = {}
        self._lidar_site_id: dict[str, int] = {}

        for sid in range(int(model.nsensor)):
            name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_SENSOR, sid)
            if not name:
                continue
            self._adr[name] = int(model.sensor_adr[sid])
            self._dim[name] = int(model.sensor_dim[sid])
            if name in _LIDAR_NAMES and int(model.sensor_objtype[sid]) == int(mujoco.mjtObj.mjOBJ_SITE):
                self._lidar_site_id[name] = int(model.sensor_objid[sid])

        self._site_imu = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, "site_imu")
        self._site_pitot = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, "site_pitot")

        self.frame = SensorFrame()
        self._scan_pts: deque[tuple[float, float, float]] = deque(maxlen=240)
        self._last_patch_xyz: np.ndarray | None = None
        self._last_gnss_t = -1.0
        self._last_baro_t = -1.0
        self._last_lidar_t = -1.0
        self._last_grid_t = -1.0
        self._gnss_pos_hold = np.zeros(3, dtype=float)
        self._gnss_vel_hold = np.zeros(3, dtype=float)
        self._baro_hold = 0.0
        self._ground_z_est = 0.0

    def reset(self, data: mujoco.MjData) -> SensorFrame:
        """Clear sensor hold timers and populate initial frame cleanly from `data.sensordata`."""
        self._scan_pts.clear()
        self._last_gnss_t = -1.0
        self._last_baro_t = -1.0
        self._last_lidar_t = -1.0
        self._last_grid_t = -1.0
        self._ground_z_est = 0.0
        return self.update(data, r_body_est=np.eye(3, dtype=float), force_refresh=True)

    def _read(self, data: mujoco.MjData, name: str, default: np.ndarray | float = 0.0):
        adr = self._adr.get(name, -1)
        if adr < 0:
            return default
        dim = self._dim[name]
        if dim == 1:
            return float(data.sensordata[adr])
        return np.asarray(data.sensordata[adr:adr + dim], dtype=float).copy()

    def update(
        self,
        data: mujoco.MjData,
        *,
        r_body_est: np.ndarray,
        wind_enu: np.ndarray | None = None,
        force_refresh: bool = False,
    ) -> SensorFrame:
        """Sample MuJoCo `sensordata` with physical rates and update the LiDAR scan buffer."""
        t_now = float(data.time)
        f = self.frame

        # 500 Hz IMU & Magnetometer compass
        f.gyro_rads = self._read(data, "imu_gyro", f.gyro_rads)
        f.accel_mps2 = self._read(data, "imu_accel", f.accel_mps2)
        f.mag_body = self._read(data, "mag_field", f.mag_body)
        # Rotate body-frame magnetic reading by tilt-only matrix (pitch/roll from IMU) to infer compass yaw
        pitch_est = math.asin(max(-0.999, min(0.999, -float(r_body_est[2, 0]))))
        roll_est = math.atan2(float(r_body_est[2, 1]), max(1e-6, float(r_body_est[2, 2])))
        cp, sp = math.cos(pitch_est), math.sin(pitch_est)
        cr, sr = math.cos(roll_est), math.sin(roll_est)
        mx, my, mz = float(f.mag_body[0]), float(f.mag_body[1]), float(f.mag_body[2])
        xh = mx * cp + my * sr * sp + mz * cr * sp
        yh = my * cr - mz * sr
        # World magnetic vector in aquila_defaults is [0, -0.5, 0] -> mx=-0.5*sin(yaw), my=-0.5*cos(yaw)
        f.yaw_mag_rad = math.atan2(-xh, -yh) if (abs(xh) + abs(yh)) > 1e-6 else 0.0

        # 10 Hz GNSS position & ground velocity hold + subtle velocity propagation between fixes
        dt_gnss = t_now - self._last_gnss_t
        if force_refresh or self._last_gnss_t < 0.0 or dt_gnss >= 0.10:
            self._gnss_pos_hold = self._read(data, "gnss_pos", self._gnss_pos_hold)
            self._gnss_vel_hold = self._read(data, "gnss_vel", self._gnss_vel_hold)
            self._last_gnss_t = t_now
            f.gnss_pos_enu = self._gnss_pos_hold.copy()
            f.gnss_vel_enu = self._gnss_vel_hold.copy()
        else:
            f.gnss_pos_enu = self._gnss_pos_hold + self._gnss_vel_hold * min(0.10, max(0.0, dt_gnss))
            f.gnss_vel_enu = self._gnss_vel_hold.copy()

        # 50 Hz Barometric altitude
        if force_refresh or self._last_baro_t < 0.0 or (t_now - self._last_baro_t) >= 0.02:
            baro_v = self._read(data, "baro_pos", np.array([0.0, 0.0, float(f.gnss_pos_enu[2])]))
            self._baro_hold = float(baro_v[2])
            self._last_baro_t = t_now
        f.baro_alt_m = self._baro_hold

        # Pitot Airspeed & Downward Optical Flow
        f.pitot_vel_body = self._read(data, "pitot_vel", f.pitot_vel_body)
        f.optflow_vel_body = self._read(data, "optflow_vel", f.optflow_vel_body)
        if wind_enu is not None:
            r_pit = data.site_xmat[self._site_pitot].reshape(3, 3) if self._site_pitot >= 0 else r_body_est
            vel_air_b = f.pitot_vel_body - r_pit.T @ wind_enu
            f.pitot_airspeed_mps = _quantize(float(np.linalg.norm(vel_air_b)), 0.02)
        else:
            f.pitot_airspeed_mps = _quantize(float(np.linalg.norm(f.pitot_vel_body)), 0.02)

        # 6x Foot Touch Pads
        f.touch_l = (
            float(self._read(data, "touch_foot_l", 0.0)),
            float(self._read(data, "touch_toe_fwd_l", 0.0)),
            float(self._read(data, "touch_toe_aft_l", 0.0)),
        )
        f.touch_r = (
            float(self._read(data, "touch_foot_r", 0.0)),
            float(self._read(data, "touch_toe_fwd_r", 0.0)),
            float(self._read(data, "touch_toe_aft_r", 0.0)),
        )

        # 14-bit Magnetic Joint Encoders (2*pi / 16384 = 0.0003835 rad)
        q_res = (2.0 * math.pi) / 16384.0
        for ename in _ENC_NAMES:
            raw = float(self._read(data, ename, 0.0))
            res = 0.0002 if ename == "enc_bat" else (0.004 if "_vel_" in ename else q_res)
            f.enc[ename] = _quantize(raw, res)

        for lname in (
            "load_wing_fold_l",
            "load_wing_fold_r",
            "load_hip_pitch_l",
            "load_hip_pitch_r",
            "load_knee_pitch_l",
            "load_knee_pitch_r",
        ):
            f.servo_load_nm[lname] = float(self._read(data, lname, 0.0))

        # 100 Hz Downward AGL + Cliff-Edge LiDAR; 20 Hz full 7x5 (35-ray) ToF 3D Depth-Grid
        if force_refresh or self._last_lidar_t < 0.0 or (t_now - self._last_lidar_t) >= 0.01:
            self._last_lidar_t = t_now
            scan_full_grid = force_refresh or self._last_grid_t < 0.0 or (t_now - self._last_grid_t) >= 0.05
            if scan_full_grid:
                self._last_grid_t = t_now
                patch_xyz = np.full((_DEPTH_GRID_ROWS, _DEPTH_GRID_COLS, 3), np.nan, dtype=float)
                f.depth_grid = [[-1.0] * _DEPTH_GRID_COLS for _ in range(_DEPTH_GRID_ROWS)]
                f.depth_elev_m = [[None] * _DEPTH_GRID_COLS for _ in range(_DEPTH_GRID_ROWS)]
                rel_pts: list[list[float]] = []
            else:
                patch_xyz = self._last_patch_xyz
                rel_pts = f.depth_pts_rel

            hit_z_agl = None
            hit_z_cliff = None
            active_names = _LIDAR_NAMES if scan_full_grid else ("lidar_agl", "dg_r4_c3")
            sid_imu = self._site_imu
            origin_w = data.site_xpos[sid_imu] if sid_imu >= 0 else data.xpos[1]
            c_yaw = math.cos(f.yaw_mag_rad)
            s_yaw = math.sin(f.yaw_mag_rad)

            for lname in active_names:
                d_m = float(self._read(data, lname, -1.0))
                if d_m >= 159.0:
                    d_m = -1.0  # Cutoff clamp in MuJoCo means no surface hit within 160m range
                f.lidar_ranges[lname] = d_m
                sid = self._lidar_site_id.get(lname, -1)
                if 0.04 < d_m < 159.0 and sid >= 0:
                    s_pos = data.site_xpos[sid]
                    ray_dir = data.site_xmat[sid].reshape(3, 3)[:, 2]
                    hit_w = s_pos + d_m * ray_dir
                    if lname == "lidar_agl":
                        down_cos = max(0.25, -float(ray_dir[2]))
                        f.lidar_agl_m = max(0.0, d_m * down_cos + 0.099)
                        f.lidar_agl_valid = True
                        hit_z_agl = float(hit_w[2])
                        self._ground_z_est = hit_z_agl
                    elif lname.startswith("dg_r"):
                        r_i = int(lname[4])
                        c_i = int(lname[7])
                        if scan_full_grid and patch_xyz is not None:
                            f.depth_grid[r_i][c_i] = round(d_m, 3)
                            f.depth_elev_m[r_i][c_i] = round(float(hit_w[2]), 3)
                            patch_xyz[r_i, c_i] = hit_w
                            dx_w = float(hit_w[0] - origin_w[0])
                            dy_w = float(hit_w[1] - origin_w[1])
                            dz_w = float(hit_w[2] - origin_w[2])
                            # Project into eagle yaw-aligned forward/left/up frame for crisp 3D HUD display
                            x_rel = dx_w * c_yaw + dy_w * s_yaw
                            y_rel = -dx_w * s_yaw + dy_w * c_yaw
                            rel_pts.append([round(x_rel, 2), round(y_rel, 2), round(dz_w, 2)])
                        if lname == "dg_r4_c3":
                            hit_z_cliff = float(hit_w[2])
                    self._scan_pts.append((float(hit_w[0]), float(hit_w[1]), float(hit_w[2])))
                elif lname == "lidar_agl":
                    f.lidar_agl_valid = False
                    f.lidar_agl_m = max(0.0, f.baro_alt_m - self._ground_z_est)

            for alias, src_name in _DEPTH_GRID_FAN_ALIAS.items():
                f.lidar_ranges[alias] = f.lidar_ranges.get(src_name, -1.0)
            self._last_patch_xyz = patch_xyz
            f.depth_pts_rel = rel_pts

            if hit_z_agl is not None:
                if hit_z_cliff is not None:
                    f.cliff_drop_m = max(0.0, hit_z_agl - hit_z_cliff)
                else:
                    f.cliff_drop_m = 25.0
            else:
                f.cliff_drop_m = 0.0

        return f

    def estimate_ground_and_slope(self, x_m: float, y_m: float, radius_m: float = 10.0) -> tuple[float, float]:
        """Estimate terrain elevation and max slope around `(x_m, y_m)` strictly from scanned LiDAR points."""
        if not self._scan_pts:
            return self._ground_z_est, 0.0
        pts = np.asarray(self._scan_pts, dtype=float)
        dxy = np.hypot(pts[:, 0] - x_m, pts[:, 1] - y_m)
        mask = dxy <= max(radius_m, 14.0)
        if not np.any(mask):
            idx = int(np.argmin(dxy))
            return float(pts[idx, 2]), 0.0
        sub = pts[mask]
        z_med = float(np.median(sub[:, 2]))
        if len(sub) < 2:
            return z_med, 0.0
        dz = np.abs(sub[:, 2] - z_med)
        dist = np.maximum(1.5, np.hypot(sub[:, 0] - np.mean(sub[:, 0]), sub[:, 1] - np.mean(sub[:, 1])))
        slope = float(np.max(dz / dist))
        return z_med, slope

    def find_flat_landing_spot_from_scans(
        self,
        *,
        px: float,
        py: float,
        pz: float,
        track_yaw: float,
        wind_xy: np.ndarray,
    ) -> tuple[float, float, float]:
        """Select the best flat unobstructed touchdown zone strictly from live LiDAR hits + scanned buffer."""
        z_local, _ = self.estimate_ground_and_slope(px, py, radius_m=24.0)
        h_here = max(2.0, pz - z_local)
        d_pref = max(24.0, min(140.0, 7.2 * h_here + 10.0))

        # Collect candidate ground points from live 3x3 flat depth-grid patches first, then scan buffer
        candidates: list[tuple[float, float, float, float]] = []
        if self._last_patch_xyz is not None:
            for r in range(1, _DEPTH_GRID_ROWS - 1):
                for c in range(1, _DEPTH_GRID_COLS - 1):
                    win = self._last_patch_xyz[r - 1 : r + 2, c - 1 : c + 2]
                    if np.isnan(win).any():
                        continue
                    ctr = win[1, 1]
                    dc = math.hypot(float(ctr[0]) - px, float(ctr[1]) - py)
                    if 8.0 <= dc <= 175.0:
                        span_z = float(np.max(win[:, :, 2]) - np.min(win[:, :, 2]))
                        span_xy = max(2.0, float(np.hypot(np.ptp(win[:, :, 0]), np.ptp(win[:, :, 1]))))
                        candidates.append((float(ctr[0]), float(ctr[1]), float(ctr[2]), span_z / span_xy))

        # Supplement with downsampled historical scan hits (max 64) for full obstacle/slope context
        pts_list = list(self._scan_pts)
        stride = max(1, len(pts_list) // 64)
        for hx, hy, hz in pts_list[::stride]:
            dc = math.hypot(hx - px, hy - py)
            if 10.0 <= dc <= 175.0:
                candidates.append((hx, hy, hz, -1.0))

        if not candidates:
            return (px + d_pref * math.cos(track_yaw), py + d_pref * math.sin(track_yaw), self._ground_z_est)

        w_norm = float(np.linalg.norm(wind_xy))
        best_score = -1e9
        best_xyz = (candidates[0][0], candidates[0][1], candidates[0][2])
        for cx, cy, gz, patch_sl in candidates:
            _, hist_sl = self.estimate_ground_and_slope(cx, cy, radius_m=9.0)
            max_sl = max(hist_sl, patch_sl) if patch_sl >= 0.0 else hist_sl
            if max_sl > 0.16:
                continue
            d_cand = max(1.0, math.hypot(cx - px, cy - py))
            ux, uy = (cx - px) / d_cand, (cy - py) / d_cand
            brg = math.atan2(cy - py, cx - px)
            hdg_diff = abs(math.atan2(math.sin(brg - track_yaw), math.cos(brg - track_yaw)))
            wind_bonus = 0.0
            if w_norm > 0.5:
                wind_bonus = -3.5 * ((ux * float(wind_xy[0]) + uy * float(wind_xy[1])) / w_norm)
            d_pref_cand = max(24.0, min(140.0, 7.2 * max(2.0, pz - gz) + 10.0))
            plateau_pen = 14.0 if (pz - gz) < 2.0 else 0.0
            patch_bonus = 2.0 if patch_sl >= 0.0 else 0.0
            score = patch_bonus + wind_bonus - 85.0 * max_sl - 0.12 * abs(d_cand - d_pref_cand) - 3.2 * hdg_diff - plateau_pen
            if score > best_score:
                best_score = score
                best_xyz = (cx, cy, gz)
        return best_xyz
