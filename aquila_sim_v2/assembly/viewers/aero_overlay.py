"""Shared MuJoCo 3D aerodynamic force-vector & wingtip wake overlay helpers."""

from __future__ import annotations

import math
from collections import deque

import mujoco
import numpy as np

from ..physics.stage4_cliff_sim import SH_SWEEP_MAX_RAD, Stage4CliffSim, Stage4Telemetry


def _add_arrow(
    scn: mujoco.MjvScene,
    idx: int,
    p0: np.ndarray,
    p1: np.ndarray,
    radius: float,
    rgba: tuple[float, float, float, float],
) -> int:
    if idx >= scn.maxgeom:
        return idx
    geom = scn.geoms[idx]
    mujoco.mjv_initGeom(
        geom,
        mujoco.mjtGeom.mjGEOM_ARROW,
        np.zeros(3, dtype=float),
        np.zeros(3, dtype=float),
        np.eye(3, dtype=float).reshape(-1),
        np.array(rgba, dtype=np.float32),
    )
    mujoco.mjv_connector(
        geom,
        mujoco.mjtGeom.mjGEOM_ARROW,
        float(radius),
        np.asarray(p0, dtype=np.float64),
        np.asarray(p1, dtype=np.float64),
    )
    return idx + 1


def _add_capsule(
    scn: mujoco.MjvScene,
    idx: int,
    p0: np.ndarray,
    p1: np.ndarray,
    radius: float,
    rgba: tuple[float, float, float, float],
) -> int:
    if idx >= scn.maxgeom:
        return idx
    geom = scn.geoms[idx]
    mujoco.mjv_initGeom(
        geom,
        mujoco.mjtGeom.mjGEOM_CAPSULE,
        np.zeros(3, dtype=float),
        np.zeros(3, dtype=float),
        np.eye(3, dtype=float).reshape(-1),
        np.array(rgba, dtype=np.float32),
    )
    mujoco.mjv_connector(
        geom,
        mujoco.mjtGeom.mjGEOM_CAPSULE,
        float(radius),
        np.asarray(p0, dtype=np.float64),
        np.asarray(p1, dtype=np.float64),
    )
    return idx + 1


def _add_sphere(
    scn: mujoco.MjvScene,
    idx: int,
    pos: np.ndarray,
    radius: float,
    rgba: tuple[float, float, float, float],
) -> int:
    if idx >= scn.maxgeom:
        return idx
    geom = scn.geoms[idx]
    mujoco.mjv_initGeom(
        geom,
        mujoco.mjtGeom.mjGEOM_SPHERE,
        np.array([radius, radius, radius], dtype=float),
        np.asarray(pos, dtype=np.float64),
        np.eye(3, dtype=float).reshape(-1),
        np.array(rgba, dtype=np.float32),
    )
    return idx + 1


def compute_foot_ground_reaction_n(
    model: mujoco.MjModel,
    data: mujoco.MjData,
    *,
    foot_only: bool = True,
) -> np.ndarray:
    """
    Compute total world-frame Ground Reaction Force [Fx, Fy, Fz] (Newtons) from MuJoCo contacts
    using `mj_contactForce` transformed by the contact frame.
    Returns force exerted BY ground ON the eagle (positive +Z upward when standing).
    """
    total = np.zeros(3, dtype=np.float64)
    f6 = np.zeros(6, dtype=np.float64)
    for c_idx in range(int(data.ncon)):
        con = data.contact[c_idx]
        g1, g2 = int(con.geom1), int(con.geom2)
        b1 = int(model.geom_bodyid[g1])
        b2 = int(model.geom_bodyid[g2])
        if (b1 == 0) == (b2 == 0):
            continue
        bird_gid = g2 if b1 == 0 else g1
        if foot_only:
            gname = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, bird_gid) or ""
            if ("foot" not in gname) and ("toe" not in gname):
                continue
        mujoco.mj_contactForce(model, data, c_idx, f6)
        # Contact frame row 0 points geom1 -> geom2; mj_contactForce acts on geom2 from geom1.
        # Therefore frame.T @ f6[:3] is force on geom2; negate if bird is geom1.
        f_on_g2_world = con.frame.reshape(3, 3).T @ f6[:3]
        total += f_on_g2_world if b1 == 0 else -f_on_g2_world
    return total


def _effective_fold(raw_f: float, max_fold: float) -> float:
    raw = max(0.0, min(1.0, raw_f))
    if raw <= 0.76:
        return raw * max_fold
    base_f = 0.76 * max_fold
    return base_f + (0.94 - base_f) * ((raw - 0.76) / 0.24)


def compute_wingtip_world_positions(sim: Stage4CliffSim) -> tuple[np.ndarray, np.ndarray]:
    """Return left and right physical wingtip world coordinates from current MuJoCo pose."""
    r_body = sim.data.xmat[sim.id_airframe].reshape(3, 3)
    fold_l = _effective_fold(float(sim.data.qpos[sim.q_sh_l]) / SH_SWEEP_MAX_RAD, sim.aero.max_fold)
    q_sh_r = getattr(sim, "q_sh_r", sim.q_sh_l)
    fold_r = _effective_fold(float(sim.data.qpos[q_sh_r]) / SH_SWEEP_MAX_RAD, sim.aero.max_fold)
    tips: list[np.ndarray] = []
    for side_sign, body_id, q_rck, ff in (
        (+1.0, sim.id_rck_l, sim.q_rck_l, fold_l),
        (-1.0, sim.id_rck_r, sim.q_rck_r, fold_r),
    ):
        r_tip = sim.aero.half_span_mov * max(0.06, 1.0 - ff)
        phi = math.radians(27.5) + float(sim.data.qpos[q_rck]) + sim.aero.dihedral_bias_rad
        tips.append(sim.data.xpos[body_id] + r_body @ np.array([0.0, side_sign * r_tip * math.cos(phi), r_tip * math.sin(phi)]))
    return tips[0], tips[1]


def append_aero_scene_vectors(
    scn: mujoco.MjvScene,
    sim: Stage4CliffSim,
    tel: Stage4Telemetry,
    *,
    show_vectors: bool = True,
    show_wind: bool | None = None,
    show_lidar_pts: bool = False,
    base_ngeom: int = 0,
    wake_history: deque[tuple[np.ndarray, np.ndarray]] | None = None,
) -> None:
    """
    Append live 3D wing-strip lift/thrust arrows, tail aero vector, Drag/Lift/Weight vectors,
    optional CFD wind-tunnel streamlines (`show_wind`), and 3D LiDAR terrain hit markers (`show_lidar_pts`).
    """
    idx = base_ngeom
    wind_vis = show_vectors if show_wind is None else show_wind

    # Real 3D LiDAR point-cloud ground hits (color-coded by distance & elevation)
    if show_lidar_pts and hasattr(sim, "sensors") and sim.sensors._last_patch_xyz is not None:
        patch = sim.sensors._last_patch_xyz
        bird_pos = np.asarray(sim.data.xpos[sim.id_airframe], dtype=float)
        for r_i in range(patch.shape[0]):
            for c_i in range(patch.shape[1]):
                pt = patch[r_i, c_i]
                if np.any(np.isnan(pt)):
                    continue
                d_m = float(np.linalg.norm(pt - bird_pos))
                if d_m < 4.5:
                    rgba = (1.0, 0.25, 0.20, 0.92)
                elif d_m < 22.0:
                    rgba = (1.0, 0.78, 0.16, 0.88)
                else:
                    rgba = (0.22, 0.94, 0.72, 0.85)
                rad = max(0.045, min(0.28, 0.012 * d_m))
                idx = _add_sphere(scn, idx, pt + np.array([0.0, 0.0, 0.03]), radius=rad, rgba=rgba)

    # Auto-Land 3D target ring + guide pylon on ground (visible even if aero vectors are toggled off)
    if getattr(tel, "autoland_active", False) or getattr(tel, "autoland_stage", "OFF") == "LANDED":
        tx = float(tel.autoland_target_x)
        ty = float(tel.autoland_target_y)
        tz = float(tel.autoland_target_z) + 0.04
        is_landed = tel.autoland_stage == "LANDED"
        ring_rgba = (0.20, 0.95, 0.45, 0.92) if is_landed else (1.0, 0.78, 0.16, 0.92)
        n_ring = 16
        r_ring = 2.4
        for ri in range(n_ring):
            a0 = 2.0 * math.pi * ri / n_ring
            a1 = 2.0 * math.pi * (ri + 1) / n_ring
            p0 = np.array([tx + r_ring * math.cos(a0), ty + r_ring * math.sin(a0), tz], dtype=float)
            p1 = np.array([tx + r_ring * math.cos(a1), ty + r_ring * math.sin(a1), tz], dtype=float)
            idx = _add_capsule(scn, idx, p0, p1, radius=0.045, rgba=ring_rgba)
        idx = _add_capsule(
            scn,
            idx,
            np.array([tx, ty, tz], dtype=float),
            np.array([tx, ty, tz + 2.8], dtype=float),
            radius=0.032,
            rgba=(0.20, 0.95, 0.45, 0.75) if is_landed else (0.25, 0.85, 1.0, 0.75),
        )

    if (not show_vectors and not wind_vis) or tel.aero is None:
        scn.ngeom = idx
        return

    ao = tel.aero
    r_body = sim.data.xmat[sim.id_airframe].reshape(3, 3)
    com_w = sim.data.subtree_com[sim.id_airframe]
    fold_l = _effective_fold(float(sim.data.qpos[sim.q_sh_l]) / SH_SWEEP_MAX_RAD, sim.aero.max_fold)
    q_sh_r = getattr(sim, "q_sh_r", sim.q_sh_l)
    fold_r = _effective_fold(float(sim.data.qpos[q_sh_r]) / SH_SWEEP_MAX_RAD, sim.aero.max_fold)

    tip_positions: list[np.ndarray] = []
    n_strips = sim.aero.n_strips
    bin_size = 3

    for side_idx, (side_sign, body_id, q_rck, fold) in enumerate(
        [(+1.0, sim.id_rck_l, sim.q_rck_l, fold_l), (-1.0, sim.id_rck_r, sim.q_rck_r, fold_r)]
    ):
        phi = math.radians(27.5) + float(sim.data.qpos[q_rck]) + sim.aero.dihedral_bias_rad
        hinge_w = sim.data.xpos[body_id]
        span_vec_b = np.array(
            [0.0, side_sign * math.cos(phi), math.sin(phi)],
            dtype=float,
        )
        span_vec_w = r_body @ span_vec_b

        r_tip = sim.aero.half_span_mov * max(0.06, 1.0 - fold)
        tip_positions.append(hinge_w + r_tip * span_vec_w)

        if show_vectors and ao.strip_forces_world is not None and ao.strip_aoa_deg is not None:
            for start in range(0, n_strips, bin_size):
                end = min(n_strips, start + bin_size)
                mid_i = (start + end - 1) // 2
                s_mid = float(sim.aero.s_norm[mid_i])
                r_mid = s_mid * sim.aero.half_span_mov * (1.0 - fold * (0.4 + 0.6 * s_mid))

                g0 = side_idx * n_strips + start
                g1 = side_idx * n_strips + end
                f_bin_b = np.sum(ao.strip_forces_world[g0:g1], axis=0)
                f_bin_w = r_body @ f_bin_b
                f_mag = float(np.linalg.norm(f_bin_w))
                if f_mag < 0.04:
                    continue

                aoa_mean = float(np.mean(ao.strip_aoa_deg[g0:g1]))
                vis_len = min(0.85, max(0.06, 0.55 * f_mag))
                p0 = hinge_w + r_mid * span_vec_w
                p1 = p0 + (vis_len / f_mag) * f_bin_w

                if aoa_mean > sim.aero.alpha_stall * (180.0 / math.pi):
                    rgba = (1.0, 0.52, 0.12, 0.92)  # Post-stall amber
                elif f_bin_b[2] >= 0.0:
                    rgba = (0.14, 0.92, 0.42, 0.92)  # Attached lift green
                else:
                    rgba = (0.28, 0.68, 1.0, 0.86)   # Upstroke/downforce blue
                idx = _add_arrow(scn, idx, p0, p1, radius=0.0085, rgba=rgba)

    # Tail aerodynamic force arrow (magenta)
    if show_vectors and ao.force_tail_body_n is not None:
        f_tail_w = r_body @ ao.force_tail_body_n
        f_tail_mag = float(np.linalg.norm(f_tail_w))
        if f_tail_mag >= 0.04:
            p_tail0 = sim.data.xpos[sim.id_tail_gimbal] - 0.06 * r_body[:, 0]
            vis_tail = min(0.70, max(0.08, 0.35 * f_tail_mag))
            idx = _add_arrow(
                scn, idx, p_tail0, p_tail0 + (vis_tail / f_tail_mag) * f_tail_w,
                radius=0.010, rgba=(0.96, 0.28, 0.88, 0.94),
            )

    # CoM net aerodynamic resultant (gold) vs gravity weight (red)
    if show_vectors:
        f_net_w = r_body @ ao.force_body_n
        f_net_mag = float(np.linalg.norm(f_net_w))
        if f_net_mag >= 0.08:
            vis_net = min(1.05, max(0.10, 0.055 * f_net_mag))
            idx = _add_arrow(
                scn, idx, com_w, com_w + (vis_net / f_net_mag) * f_net_w,
                radius=0.014, rgba=(1.0, 0.86, 0.14, 0.96),
            )
        weight_n = sim.aero.mass_kg * abs(float(sim.model.opt.gravity[2]))
        idx = _add_arrow(
            scn, idx, com_w, com_w - np.array([0.0, 0.0, 0.055 * weight_n], dtype=float),
            radius=0.013, rgba=(0.95, 0.18, 0.18, 0.86),
        )

    # Relative airflow direction + Drag arrow (orange) + lightweight parallel-inlet CFD wind-tunnel streamlines
    env = getattr(sim, "env", None)
    wind_w = (
        np.asarray(env.wind_velocity_enu(com_w), dtype=float)
        if env is not None
        else np.zeros(3, dtype=float)
    )
    vel_w = np.asarray(sim.data.qvel[:3], dtype=float)
    rel_flow_w = wind_w - vel_w  # Vector air moves relative to the eagle
    flow_speed = float(np.linalg.norm(rel_flow_w))
    if flow_speed >= 0.45:
        flow_dir = rel_flow_w / flow_speed
        if show_vectors and ao.drag_n >= 0.06:
            vis_drag = min(1.10, max(0.28, 0.26 * float(ao.drag_n)))
            p_drag0 = com_w + 0.13 * r_body[:, 2] + 0.10 * r_body[:, 1]
            idx = _add_arrow(
                scn, idx, p_drag0, p_drag0 + vis_drag * flow_dir,
                radius=0.012, rgba=(1.0, 0.36, 0.12, 0.96),
            )

        if wind_vis:
            ref_up = np.array([0.0, 0.0, 1.0], dtype=float)
            lat_vec = np.cross(ref_up, flow_dir)
            if float(np.linalg.norm(lat_vec)) < 1e-4:
                lat_vec = r_body[:, 1]
            else:
                lat_vec /= float(np.linalg.norm(lat_vec))
            up_vec = np.cross(flow_dir, lat_vec)
            up_vec /= max(1e-6, float(np.linalg.norm(up_vec)))

            # Lightweight CFD streamlines: straight parallel inlet upstream, smooth potential curve over wing/keel, downwash strictly aft!
            phase_s = (float(sim.data.time) * max(1.8, flow_speed)) % 2.1
            downwash_tot = max(-0.18, min(0.06, -0.014 * float(ao.lift_n)))
            span_scale_vis = max(0.26, 1.0 - 0.5 * (fold_l + fold_r))

            # 5 clean streamlines x 10 segments = 50 light geoms total (fast 60 FPS!)
            smoke_rakes = (
                (0.0, +0.06, +0.065),
                (0.0, -0.06, -0.045),
                (-0.24 * span_scale_vis, +0.02, +0.055),
                (+0.24 * span_scale_vis, +0.02, +0.055),
                (0.0, +0.16, +0.025),
            )
            n_segs = 10
            s_start, s_end = -0.95, 1.15
            ds = (s_end - s_start) / n_segs
            for off_y, off_z, crest_pk in smoke_rakes:
                pts = []
                for k in range(n_segs + 1):
                    s = s_start + k * ds
                    # Strict zero displacement upstream (< -0.24m); localize airfoil/body deflection around [-0.20..+0.25]; wake aft (> +0.08m)
                    bump = math.exp(-(s / 0.21) ** 2) if s > -0.45 else 0.0
                    wake = downwash_tot * (1.0 - math.exp(-(s - 0.08) / 0.36)) if s > 0.08 else 0.0
                    z_local = off_z + crest_pk * bump + wake
                    pts.append(com_w + s * flow_dir + off_y * lat_vec + z_local * up_vec)

                for k in range(n_segs):
                    s_mid = s_start + (k + 0.5) * ds
                    env_a = max(0.14, min(0.62, 0.62 * (1.0 - ((s_mid - 0.10) / 1.25) ** 4)))
                    pulse = 0.68 + 0.32 * math.sin((s_mid - phase_s) * 5.8)
                    accel = 1.0 if abs(s_mid) > 0.28 else 1.25  # Slightly warmer cyan over upper acceleration crest
                    col = (min(1.0, 0.72 * accel), 0.94, 1.0, env_a * pulse) if crest_pk > 0 else (0.50, 0.80, 1.0, env_a * pulse)
                    idx = _add_capsule(scn, idx, pts[k], pts[k + 1], radius=0.0024, rgba=col)

            # Compact 6-segment trailing wingtip vortices (12 capsules total)
            if len(tip_positions) == 2 and (abs(float(ao.lift_n)) >= 1.2 or flow_speed >= 2.5):
                n_vtx = 6
                vtx_len = 0.90
                for w_sign, tip_p in ((+1.0, tip_positions[0]), (-1.0, tip_positions[1])):
                    v_pts = []
                    for k in range(n_vtx + 1):
                        d = (k / n_vtx) * vtx_len
                        r_v = 0.012 + 0.025 * math.sqrt(max(0.0, d))
                        theta_v = w_sign * (float(sim.data.time) * max(2.0, flow_speed) * 7.5 - d * 7.0)
                        dw_v = downwash_tot * 0.60 * (d / vtx_len)
                        v_pts.append(tip_p + d * flow_dir + (r_v * math.cos(theta_v)) * lat_vec + (r_v * math.sin(theta_v) + dw_v) * up_vec)
                    for k in range(n_vtx):
                        fade = 0.50 * (1.0 - k / (n_vtx + 1.0))
                        idx = _add_capsule(scn, idx, v_pts[k], v_pts[k + 1], radius=0.0022, rgba=(0.42, 0.84, 1.0, fade))

    # Optional wingtip wake ribbon filaments
    if show_vectors and wake_history is not None and len(tip_positions) == 2:
        pts_prev = list(wake_history)
        n_pts = len(pts_prev)
        for k in range(1, n_pts):
            alpha = 0.12 + 0.50 * (k / max(1, n_pts - 1))
            for w_idx in (0, 1):
                p_prev = pts_prev[k - 1][w_idx]
                p_curr = pts_prev[k][w_idx]
                if float(np.linalg.norm(p_curr - p_prev)) > 1e-4:
                    idx = _add_capsule(
                        scn, idx, p_prev, p_curr, radius=0.0045, rgba=(0.65, 0.88, 1.0, alpha),
                    )

    scn.ngeom = idx


COVER_MODES: tuple[str, ...] = ("COVERED", "XRAY", "SKELETON")
LIVERIES: tuple[str, ...] = ("GOLDEN", "BALD")

_LIVERY_RGB: dict[str, dict[str, tuple[float, float, float]]] = {
    "GOLDEN": {
        "mat_cover_mantle": (0.24, 0.16, 0.10),
        "mat_cover_breast": (0.34, 0.22, 0.13),
        "mat_cover_nape": (0.62, 0.44, 0.17),
        "mat_head_gold": (0.58, 0.41, 0.16),
        "mat_cover_cere": (0.88, 0.68, 0.12),
        "mat_cover_beak_tip": (0.20, 0.18, 0.17),
        "mat_cover_iris": (0.82, 0.56, 0.10),
        "mat_cover_tarsus": (0.78, 0.60, 0.20),
    },
    "BALD": {
        "mat_cover_mantle": (0.16, 0.11, 0.08),
        "mat_cover_breast": (0.18, 0.12, 0.09),
        "mat_cover_nape": (0.94, 0.93, 0.90),
        "mat_head_gold": (0.94, 0.93, 0.90),
        "mat_cover_cere": (0.92, 0.74, 0.14),
        "mat_cover_beak_tip": (0.90, 0.72, 0.14),
        "mat_cover_iris": (0.90, 0.78, 0.20),
        "mat_cover_tarsus": (0.88, 0.68, 0.16),
    },
}

_SHELL_MATS = ("mat_cover_mantle", "mat_cover_breast", "mat_cover_nape", "mat_cover_tarsus")
_FACIAL_MATS = ("mat_cover_cere", "mat_cover_beak_tip", "mat_cover_iris")


def apply_eagle_cover_appearance(
    model: mujoco.MjModel,
    cover_mode: str = "COVERED",
    livery: str = "GOLDEN",
) -> None:
    """Update MuJoCo outer eagle shell transparency (`COVERED` / `XRAY` / `SKELETON`) and livery (`GOLDEN` / `BALD`)."""
    mode = str(cover_mode).upper()
    liv = str(livery).upper()
    if mode not in COVER_MODES:
        mode = "COVERED"
    if liv not in LIVERIES:
        liv = "GOLDEN"

    palette = _LIVERY_RGB[liv]
    for mat_name, rgb in palette.items():
        mid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_MATERIAL, mat_name)
        if mid < 0:
            continue
        if mode == "COVERED":
            alpha = 1.0
        elif mode == "XRAY":
            alpha = 0.85 if mat_name in _FACIAL_MATS else 0.22
        else:  # SKELETON
            alpha = 0.0 if mat_name in _SHELL_MATS else 1.0
        model.mat_rgba[mid, 0] = float(rgb[0])
        model.mat_rgba[mid, 1] = float(rgb[1])
        model.mat_rgba[mid, 2] = float(rgb[2])
        model.mat_rgba[mid, 3] = float(alpha)

