"""
Standalone Interactive Parts Inspector & Center-Gimbal Lab Demo.
Mounts the full Stage 3/4 eagle on the Center Gimbal Stand (no outdoor world,
no body cover by default) with a separate browser Parts List: clicking any part
highlights ONLY that part in 3D and draws a live floating label on it.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import sys
import threading
import time
import webbrowser

import mujoco
import mujoco.viewer
import numpy as np

from aquila_sim_v2.assembly.physics.stage4_cliff_sim import Stage4CliffSim
from aquila_sim_v2.assembly.viewers.aero_overlay import (
    COVER_MODES,
    LIVERIES,
    append_aero_scene_vectors,
    apply_eagle_cover_appearance,
)
from aquila_sim_v2.assembly.viewers.run_stage4_cliff_flight import _tile_split_windows


@dataclass(frozen=True)
class PartSpec:
    id: str
    group: str
    title: str
    label: str
    spec: str
    purpose: str
    controls: str
    geoms: tuple[str, ...]
    anchor_geom: str


PARTS_CATALOG: tuple[PartSpec, ...] = (
    PartSpec(
        id="motors",
        group="Powertrain",
        title="X2830 Brushless Motors (L/R)",
        label="X2830-1000KV Motors",
        spec="Dual 1000 KV BLDC, Rm=0.085 ohm, 3S LiPo bus",
        purpose="Generates main wing-flapping power; differential L/R speed assists roll control.",
        controls="Up / Down (Throttle) or Flap / Soar",
        geoms=("stator_l", "bell_l", "mshaft_l", "mount_flange_l", "stator_r", "bell_r", "mshaft_r", "mount_flange_r"),
        anchor_geom="stator_l",
    ),
    PartSpec(
        id="gears",
        group="Powertrain",
        title="24:1 Compound Spur Gears (L/R)",
        label="24:1 Gears (12T->60T, 10T->48T)",
        spec="Stage 1: 12T->60T (m=0.5), Stage 2: 10T->48T (m=0.8)",
        purpose="Reduces high-RPM brushless spin by 24:1 into high-torque wingbeat crank rotation (0.8..5.5 Hz).",
        controls="Up / Down (drives crank at 0.8..5.5 Hz)",
        geoms=("g12_l", "g60_l", "g10_l", "g48_l", "lay_rod_l", "crk_rod_l", "g12_r", "g60_r", "g10_r", "g48_r", "lay_rod_r", "crk_rod_r"),
        anchor_geom="g48_l",
    ),
    PartSpec(
        id="fourbar",
        group="Powertrain",
        title="Grashof 4-Bar Linkage (L/R)",
        label="4-Bar Crank & 65mm Con-Rod",
        spec="20.78 mm crank + 65 mm con-rod + shoulder rocker (+/-27.5 deg)",
        purpose="Converts continuous 360-deg gear crank rotation into +/-27.5 deg (55 deg) asymmetric wing stroke.",
        controls="Up / Down (Flapping stroke)",
        geoms=("crk_arm_l", "conrod_geom_l", "rocker_cuff_l", "wing_root_geom_l", "crk_arm_r", "conrod_geom_r", "rocker_cuff_r", "wing_root_geom_r"),
        anchor_geom="conrod_geom_l",
    ),
    PartSpec(
        id="battery",
        group="Powertrain",
        title="Sliding 3S 1300 mAh LiPo Battery",
        label="3S LiPo Battery (+/-14 mm Rail)",
        spec="145 g pack on linear CG trim rail (-14..+14 mm)",
        purpose="Powers the entire eagle and slides forward/aft to shift Center of Gravity for climb, cruise, or swoop trim.",
        controls="8 / 9 (Pitch) & D (Swoop CG shift)",
        geoms=("lipo_geom",),
        anchor_geom="lipo_geom",
    ),
    PartSpec(
        id="chassis",
        group="Airframe",
        title="Carbon Rib Chassis & Firewalls",
        label="CNC Carbon Rib Chassis",
        spec="Unified torso spine, CNC motor firewalls & shoulder pillars",
        purpose="Structural backbone holding the motors, gearboxes, battery rail, legs, tail, and avionics in alignment.",
        controls="Gimbal-pinned at center (Pitch/Roll/Yaw free)",
        geoms=("chassis_geom", "firewall_l", "firewall_r", "sh_col_l", "sh_col_r", "post_mot_l", "post_mot_r", "brg_lay_l", "brg_lay_r", "brg_o2_l", "brg_o2_r", "sh_brg_l", "sh_brg_r"),
        anchor_geom="chassis_geom",
    ),
    PartSpec(
        id="wing_fold",
        group="Wings",
        title="Wing Z-Fold Servos & Carbon Spars",
        label="Z-Fold Servos & Wing Spars",
        spec="3-segment Z-fold (Humerus, Forearm, Hand) + servo horns",
        purpose="Tucks wings on upstroke for thrust, tucks inside wing in turns, and folds 50% into M-swoop for high-speed dives.",
        controls="D (M-Swoop 50%) & Left / Right (Inside-wing tuck)",
        geoms=("fold_servo_l", "fold_horn_geom_l", "wing_hum_geom_l", "wing_for_geom_l", "wing_hnd_geom_l", "fold_servo_r", "fold_horn_geom_r", "wing_hum_geom_r", "wing_for_geom_r", "wing_hnd_geom_r"),
        anchor_geom="fold_servo_l",
    ),
    PartSpec(
        id="alula",
        group="Wings",
        title="Leading-Edge Alula (L/R)",
        label="Leading-Edge Alula Slot",
        spec="High-AoA leading-edge vortex slot preventing tip stall",
        purpose="Flips open at low airspeed / high angle of attack to maintain lift and prevent wingtip stall during takeoff and flare.",
        controls="Auto-deploys on climb / low airspeed; closes in [D] Swoop",
        geoms=("alula_geom_l", "alula_geom_r"),
        anchor_geom="alula_geom_l",
    ),
    PartSpec(
        id="feathers",
        group="Wings",
        title="Shingled Wing Feathers (T1-T4, S1-S5, P5-P10)",
        label="30 Z-Staggered Feathers",
        spec="Airtight overlapping tertials/secondaries + slotted P6-P10 tips",
        purpose="Forms the cambered aerodynamic lifting surface; slotted outer primaries (P6-P10) reduce induced tip-vortex drag.",
        controls="Fans automatically with wing Z-fold",
        geoms=(
            "t1_geom_l", "t2_geom_l", "t3_geom_l", "t4_geom_l",
            "s1_geom_l", "s2_geom_l", "s3_geom_l", "s4_geom_l", "s5_geom_l",
            "p5_geom_l", "p6_geom_l", "p7_geom_l", "p8_geom_l", "p9_geom_l", "p10_geom_l",
            "t1_geom_r", "t2_geom_r", "t3_geom_r", "t4_geom_r",
            "s1_geom_r", "s2_geom_r", "s3_geom_r", "s4_geom_r", "s5_geom_r",
            "p5_geom_r", "p6_geom_r", "p7_geom_r", "p8_geom_r", "p9_geom_r", "p10_geom_r",
        ),
        anchor_geom="p8_geom_l",
    ),
    PartSpec(
        id="tail",
        group="Tail",
        title="4-DOF Active Tail & Fan Servos",
        label="4-DOF Tail (Pitch/Roll/Yaw/Spread)",
        spec="Twin tail servos + horns + 5-feather rectrix fan",
        purpose="Provides pitch elevator, bank roll, yaw steering, and fan-spread braking during turns, swoop, and landing flare.",
        controls="Left / Right (Bank/Yaw), 8 / 9 (Pitch), D (Swoop furl)",
        geoms=("tail_servo_p", "tail_servo_r", "tail_horn_p_geom", "tail_horn_r_geom", "tail_hub_geom", "geom_t_l3", "geom_t_l2", "geom_t_mid", "geom_t_r2", "geom_t_r3"),
        anchor_geom="tail_hub_geom",
    ),
    PartSpec(
        id="leg_servos",
        group="RAVEN Legs",
        title="RAVEN Hip & Knee Actuators (L/R)",
        label="RAVEN Hip & Knee Servos",
        spec="Hip abduction/pitch servos + pelvis knee actuators & brass horns",
        purpose="Drives bipedal walking balance, crouch-preload, catapult jump takeoff, and landing run-out braking.",
        controls="Auto-tucks in wind; extends when Wind [T] is OFF",
        geoms=("abd_servo_l", "abd_servo_r", "yoke_geom_l", "hip_servo_geom_l", "knee_servo_geom_l", "knee_horn_geom_l", "yoke_geom_r", "hip_servo_geom_r", "knee_servo_geom_r", "knee_horn_geom_r"),
        anchor_geom="knee_servo_geom_l",
    ),
    PartSpec(
        id="legs_claws",
        group="RAVEN Legs",
        title="Articulated Legs & 4-Toe Eagle Claws",
        label="RAVEN Legs & 4-Toe Claws",
        spec="Femur, tibia, tarsus + compliant foot & 4-toe tendon claws",
        purpose="Absorbs landing impact, walks on ground, tucks cleanly in flight to cut drag, and grips perches.",
        controls="Tucks with airspeed; extends at low speed",
        geoms=(
            "femur_geom_l", "tibia_geom_l", "tarsus_geom_l", "foot_hub_geom_l", "foot_heel_pad_l",
            "toe_front_geom_l", "toe_pad_mid_l", "toe_pad_in_l", "toe_pad_out_l", "toe_rear_geom_l", "toe_pad_rear_l",
            "femur_geom_r", "tibia_geom_r", "tarsus_geom_r", "foot_hub_geom_r", "foot_heel_pad_r",
            "toe_front_geom_r", "toe_pad_mid_r", "toe_pad_in_r", "toe_pad_out_r", "toe_rear_geom_r", "toe_pad_rear_r",
        ),
        anchor_geom="tarsus_geom_l",
    ),
    PartSpec(
        id="head",
        group="Avionics",
        title="2-DOF Horizon-Stabilized Head & Beak",
        label="2-DOF Head Gimbal",
        spec="Pan/tilt neck gimbal + amber iris eyes + hooked beak",
        purpose="Keeps the eagle's eyes, FPV camera, and forward ToF LiDAR level with the horizon while the body banks or pitches.",
        controls="Stabilizes horizon automatically during bank & pitch",
        geoms=("head_geom", "beak_geom", "eye_iris_l", "eye_iris_r", "eye_l", "eye_r"),
        anchor_geom="head_geom",
    ),
    PartSpec(
        id="sensor_imu_gnss",
        group="Sensors (84 Total)",
        title="Flight Stack: IMU / GNSS / Mag / Baro (6 ch)",
        label="IMU + GNSS + Mag + Baro (6 ch)",
        spec="1 Gyro + 1 Accel + 1 Mag + 2 FramePos (GNSS/Baro) + 1 FrameLinVel",
        purpose="Estimates 3D roll/pitch/heading, altitude, and GPS position/velocity for flight stabilization and Auto-Land.",
        controls="Mounted on upper spine; always active",
        geoms=("sensor_gps_imu_board",),
        anchor_geom="sensor_gps_imu_board",
    ),
    PartSpec(
        id="sensor_pitot",
        group="Sensors (84 Total)",
        title="Pitot Airspeed Probe (1 ch)",
        label="Pitot Airspeed Probe (1 ch)",
        spec="Forward stagnation/static airspeed probe on beak nose (24 mm)",
        purpose="Measures true airspeed to schedule wingbeat frequency, stall-preventing alula, and landing flare speed.",
        controls="Measures live airspeed in Lab Wind [T]",
        geoms=("sensor_pitot_tube", "sensor_pitot_tip"),
        anchor_geom="sensor_pitot_tip",
    ),
    PartSpec(
        id="sensor_belly_lidar",
        group="Sensors (84 Total)",
        title="Belly AGL LiDAR + Optical Flow (2 ch)",
        label="Belly AGL LiDAR + OptFlow (2 ch)",
        spec="1 downward 100 Hz AGL rangefinder + 1 ground-velocity optical flow lens",
        purpose="Measures exact height above ground (AGL) for landing flare timing, cliff-edge detection, and low-altitude hold.",
        controls="LiDAR ray shown when selected (or press [L])",
        geoms=("sensor_lidar_belly_pod", "sensor_lidar_belly_lens"),
        anchor_geom="sensor_lidar_belly_lens",
    ),
    PartSpec(
        id="sensor_head_tof",
        group="Sensors (84 Total)",
        title="Head 7x5 ToF LiDAR + FPV Cam (35 ch)",
        label="Head 7x5 ToF LiDAR + FPV (35 ch)",
        spec="35-ray 7x5 depth-grid ToF LiDAR (20 Hz) + Eagle-Eye FPV lens",
        purpose="Scans terrain slope and obstacles ahead to build the 3D point cloud and pick safe flat landing spots.",
        controls="35 LiDAR rays shown when selected (or press [L])",
        geoms=("sensor_head_lidar_pod", "sensor_head_cam_lens"),
        anchor_geom="sensor_head_lidar_pod",
    ),
    PartSpec(
        id="sensor_encoders",
        group="Sensors (84 Total)",
        title="Joint Position & Velocity Encoders (28 ch)",
        label="28x Joint Encoders (24 pos + 4 vel)",
        spec="14-bit rotary/linear encoders inside motor cranks, wing, tail & leg joints",
        purpose="Gives closed-loop angle and speed feedback for crank phase sync, Z-fold tracking, and bipedal walking IK.",
        controls="Internal to motors & servos; active on every joint",
        geoms=("mshaft_l", "mshaft_r", "crk_rod_l", "crk_rod_r", "fold_servo_l", "fold_servo_r", "tail_servo_p", "tail_servo_r", "abd_servo_l", "abd_servo_r", "hip_servo_geom_l", "hip_servo_geom_r", "knee_servo_geom_l", "knee_servo_geom_r"),
        anchor_geom="crk_rod_l",
    ),
    PartSpec(
        id="sensor_load_cells",
        group="Sensors (84 Total)",
        title="Servo Actuator Load Cells (6 ch)",
        label="6x Servo Load Cells (Torque)",
        spec="6 actuator force/torque sensors inside wing-fold & leg servos",
        purpose="Monitors real-time joint torque/load to detect wing overload, ground push-off, and servo saturation.",
        controls="Internal to wing-fold & leg servos",
        geoms=("fold_servo_l", "fold_servo_r", "hip_servo_geom_l", "hip_servo_geom_r", "knee_servo_geom_l", "knee_servo_geom_r"),
        anchor_geom="fold_servo_l",
    ),
    PartSpec(
        id="sensor_foot_touch",
        group="Sensors (84 Total)",
        title="Foot & Toe Touch Sensors (6 ch)",
        label="6x Foot & Toe Touch Pads",
        spec="Heel, front-toe & rear-hallux contact force pads on L/R claws",
        purpose="Detects ground contact, stance vs swing phase during walking, stumble recovery, and touchdown braking.",
        controls="Mounted under L/R claw pads",
        geoms=("foot_heel_pad_l", "toe_pad_mid_l", "toe_pad_rear_l", "foot_heel_pad_r", "toe_pad_mid_r", "toe_pad_rear_r"),
        anchor_geom="foot_heel_pad_l",
    ),
    PartSpec(
        id="stand",
        group="Test Rig",
        title="Center Gimbal Lab Stand",
        label="Center Gimbal Pivot (Z=0.85 m)",
        spec="CoM ball-joint pivot; locks X/Y/Z while Pitch/Roll/Yaw tilt freely",
        purpose="Holds the eagle stationary at Z=0.85 m in lab wind so you can inspect every mechanism and body tilt up close.",
        controls="Holds eagle stationary in lab wind",
        geoms=("stand_base", "stand_post", "stand_arm", "stand_gimbal_ring", "stand_gimbal_pivot"),
        anchor_geom="stand_gimbal_pivot",
    ),
)

PARTS_BY_ID: dict[str, PartSpec] = {p.id: p for p in PARTS_CATALOG}


_INSPECTOR_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Aquila Orni-2 — Interactive Parts Inspector</title>
<style>
  :root{--bg:#0d121a;--card:#151c27;--bd:#253145;--tx:#e8eef7;--mut:#8fa2bd;--acc:#f5b731;--cyan:#38bdf8;}
  *{box-sizing:border-box;margin:0;padding:0;font-family:Segoe UI,system-ui,sans-serif;}
  body{background:var(--bg);color:var(--tx);padding:12px;font-size:13px;}
  h1{font-size:15px;font-weight:700;margin-bottom:4px;color:#fff;}
  .sub{font-size:11.5px;color:var(--mut);margin-bottom:10px;}
  .bar{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:10px;}
  button{background:#1d2738;color:var(--tx);border:1px solid var(--bd);border-radius:6px;padding:6px 10px;cursor:pointer;font-size:12px;font-weight:600;}
  button:hover{border-color:var(--cyan);color:#fff;}
  button.act{background:#2a2310;border-color:var(--acc);color:var(--acc);}
  button.clr{background:#2b1920;border-color:#d9534f;color:#ffb4b2;}
  .info{background:var(--card);border:1px solid var(--bd);border-radius:8px;padding:10px 12px;margin-bottom:10px;min-height:66px;}
  .info .ttl{font-size:13.5px;font-weight:700;color:var(--acc);margin-bottom:3px;}
  .info .sp{font-size:12px;color:var(--tx);margin-bottom:2px;}
  .info .ct{font-size:11.5px;color:var(--cyan);}
  .grp{margin-bottom:10px;}
  .glbl{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);margin:8px 0 4px 2px;font-weight:700;}
  .grid{display:grid;grid-template-columns:1fr;gap:5px;}
  .item{display:flex;justify-content:space-between;align-items:center;text-align:left;padding:8px 10px;background:var(--card);border:1px solid var(--bd);border-radius:7px;cursor:pointer;color:var(--tx);}
  .item:hover{border-color:var(--cyan);}
  .item.sel{border-color:var(--acc);background:#241f12;box-shadow:0 0 0 1px rgba(245,183,49,.35);}
  .item .name{font-weight:600;font-size:12.5px;}
  .item .tag{font-size:11px;color:var(--mut);}
  .stat{font-size:11.5px;color:var(--mut);margin-bottom:8px;background:#111722;padding:6px 10px;border-radius:6px;border:1px solid var(--bd);}
</style>
</head>
<body>
  <h1>Aquila Orni-2 — Parts Inspector (Center Gimbal)</h1>
  <div class="sub">Click any mechanism below to highlight &amp; label it live in the 3D viewer (one at a time).</div>
  <div class="stat" id="stat">Mode: -- | Pitch: -- | Roll: -- | Flap: --</div>
  <div class="bar">
    <button onclick="sendCmd('flap')">Flap</button>
    <button onclick="sendCmd('soar')">Soar</button>
    <button onclick="sendCmd('bank_left')">Bank Left</button>
    <button onclick="sendCmd('bank_right')">Bank Right</button>
    <button onclick="sendCmd('bank_center')">Level</button>
    <button onclick="sendCmd('swoop')">Swoop [D]</button>
    <button onclick="sendCmd('toggle_wind')">Wind [T]</button>
    <button onclick="sendCmd('reset')">Reset [R]</button>
    <button id="btnFocus" class="act" onclick="toggleFocus()">Auto-Zoom: ON</button>
    <button class="clr" onclick="selectPart('')">Clear Highlight</button>
  </div>
  <div class="info" id="infoBox">
    <div class="ttl">No Part Selected</div>
    <div class="sp">Select any item from the list below to highlight it and show its 3D label.</div>
    <div class="ct">Tip: Use keyboard arrows, [D] Swoop, [8/9] Pitch, [T] Wind, [X] Cover/X-Ray in the 3D window too.</div>
  </div>
  <div id="listRoot"></div>
<script>
const PARTS = __PARTS_JSON__;
let curId = "";
let autoFocus = true;

function toggleFocus(){
  autoFocus = !autoFocus;
  const b = document.getElementById("btnFocus");
  b.textContent = "Auto-Zoom: " + (autoFocus ? "ON" : "OFF");
  b.className = autoFocus ? "act" : "";
  fetch("/cmd", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({cmd:"set_focus", value:autoFocus})});
}

function renderList(){
  const root = document.getElementById("listRoot");
  root.innerHTML = "";
  const groups = [...new Set(PARTS.map(p => p.group))];
  for(const g of groups){
    const wrap = document.createElement("div");
    wrap.className = "grp";
    const h = document.createElement("div");
    h.className = "glbl";
    h.textContent = g;
    wrap.appendChild(h);
    const grid = document.createElement("div");
    grid.className = "grid";
    for(const p of PARTS.filter(x => x.group === g)){
      const btn = document.createElement("button");
      btn.className = "item" + (p.id === curId ? " sel" : "");
      btn.innerHTML = `<span class="name">${p.title}</span><span class="tag">${p.geoms.length} parts</span>`;
      btn.onclick = () => selectPart(p.id === curId ? "" : p.id);
      grid.appendChild(btn);
    }
    wrap.appendChild(grid);
    root.appendChild(wrap);
  }
}

function updateInfo(){
  const box = document.getElementById("infoBox");
  const p = PARTS.find(x => x.id === curId);
  if(!p){
    box.innerHTML = `<div class="ttl">No Part Selected</div><div class="sp">Select any item from the list below to highlight it and show its 3D label.</div><div class="ct">Tip: Use keyboard arrows, [D] Swoop, [8/9] Pitch, [T] Wind, [X] Cover/X-Ray in the 3D window too.</div>`;
    return;
  }
  box.innerHTML = `<div class="ttl">${p.title}</div><div class="sp"><b>Spec:</b> ${p.spec}</div><div class="sp"><b>Used for:</b> ${p.purpose}</div><div class="ct">Driven by: ${p.controls}</div>`;
}

async function selectPart(id){
  curId = id || "";
  renderList();
  updateInfo();
  await fetch("/cmd", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({cmd:"select_part", value:curId})});
}

async function sendCmd(cmd){
  await fetch("/cmd", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({cmd})});
}

async function pollState(){
  try{
    const r = await fetch("/state");
    if(r.ok){
      const s = await r.json();
      document.getElementById("stat").textContent =
        `Mode: ${s.mode} | Pitch: ${s.pitch.toFixed(1)} deg | Roll: ${s.roll.toFixed(1)} deg | Flap: ${s.flap_hz.toFixed(2)} Hz | Fold: ${s.fold_pct.toFixed(0)}% | Wind: ${s.wind.toFixed(1)} m/s`;
    }
  }catch(e){}
}
renderList();
setInterval(pollState, 250);
</script>
</body>
</html>
"""


class PartsInspectorServer:
    """Zero-dependency local HTTP server for the clickable Parts Inspector UI."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8772) -> None:
        self.host = host
        self.port = port
        self._cmd_q: queue.Queue[dict] = queue.Queue()
        self._state: dict = {"mode": "AIR_SOAR", "pitch": 0.0, "roll": 0.0, "flap_hz": 0.0, "fold_pct": 0.0, "wind": 5.5}
        self._lock = threading.Lock()
        self._httpd: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        parts_payload = json.dumps([
            {"id": p.id, "group": p.group, "title": p.title, "spec": p.spec, "purpose": p.purpose, "controls": p.controls, "geoms": list(p.geoms)}
            for p in PARTS_CATALOG
        ])
        self._html_bytes = _INSPECTOR_HTML.replace("__PARTS_JSON__", parts_payload).encode("utf-8")

    def start(self) -> str:
        parent = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, fmt: str, *args: object) -> None:
                return

            def do_GET(self) -> None:
                if self.path == "/" or self.path.startswith("/?"):
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(parent._html_bytes)))
                    self.end_headers()
                    self.wfile.write(parent._html_bytes)
                elif self.path == "/state":
                    with parent._lock:
                        raw = json.dumps(parent._state).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(raw)))
                    self.end_headers()
                    self.wfile.write(raw)
                else:
                    self.send_error(404)

            def do_POST(self) -> None:
                if self.path != "/cmd":
                    self.send_error(404)
                    return
                n = int(self.headers.get("Content-Length", "0") or "0")
                body = self.rfile.read(n) if n > 0 else b"{}"
                try:
                    msg = json.loads(body.decode("utf-8"))
                except Exception:
                    msg = {}
                parent._cmd_q.put(msg)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"ok":true}')

        self._httpd = ThreadingHTTPServer((self.host, self.port), Handler)
        self.port = int(self._httpd.server_address[1])
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return f"http://{self.host}:{self.port}"

    def pop_commands(self) -> list[dict]:
        out: list[dict] = []
        while True:
            try:
                out.append(self._cmd_q.get_nowait())
            except queue.Empty:
                break
        return out

    def update_state(self, state: dict) -> None:
        with self._lock:
            self._state = state

    def open_browser(self) -> None:
        url = f"http://{self.host}:{self.port}"
        if os.name == "nt":
            for exe in ("msedge.exe", "chrome.exe"):
                found = shutil.which(exe)
                if found:
                    subprocess.Popen([found, f"--app={url}", "--window-size=640,900"])
                    return
        webbrowser.open(url)

    def stop(self) -> None:
        if self._httpd is not None:
            self._httpd.shutdown()
            self._httpd.server_close()
            self._httpd = None


def apply_part_highlight(
    model: mujoco.MjModel,
    base_rgba: np.ndarray,
    part_id: str | None,
) -> tuple[int, str]:
    """Highlight ONLY the selected part's geoms in gold and dim other visible parts."""
    model.geom_rgba[:] = base_rgba
    if not part_id or part_id not in PARTS_BY_ID:
        return -1, ""
    part = PARTS_BY_ID[part_id]
    hi_ids = {
        mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, gname)
        for gname in part.geoms
    }
    hi_ids.discard(-1)
    for gid in range(model.ngeom):
        gname = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_GEOM, gid) or ""
        if gname == "lab_floor":
            continue
        if gid in hi_ids:
            model.geom_rgba[gid] = np.array([1.0, 0.84, 0.14, 1.0], dtype=np.float32)
        elif base_rgba[gid, 3] > 0.05:
            alpha = 0.12 if gname == "chassis_geom" else 0.30
            model.geom_rgba[gid, 3] = np.float32(min(float(base_rgba[gid, 3]), alpha))
    anchor_gid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, part.anchor_geom)
    return int(anchor_gid), part.label


def draw_part_label_3d(scn: mujoco.MjvScene, data: mujoco.MjData, anchor_gid: int, label: str) -> None:
    """Append a floating 3D marker & text label at the selected part's live position."""
    if anchor_gid < 0 or not label or scn.ngeom >= scn.maxgeom:
        return
    pos = np.array(data.geom_xpos[anchor_gid], dtype=np.float64) + np.array([0.0, 0.0, 0.075], dtype=np.float64)
    g = scn.geoms[scn.ngeom]
    mujoco.mjv_initGeom(
        g,
        mujoco.mjtGeom.mjGEOM_SPHERE,
        np.array([0.011, 0.011, 0.011], dtype=np.float64),
        pos,
        np.eye(3, dtype=np.float64).ravel(),
        np.array([1.0, 0.86, 0.12, 0.95], dtype=np.float32),
    )
    g.label = label[:99]
    scn.ngeom += 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Aquila Orni-2 Standalone Parts Inspector (Center Gimbal)")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open the Parts Inspector browser window")
    args = parser.parse_args()

    sim = Stage4CliffSim(world="gimbal")
    cover_idx = 2  # SKELETON (no outer body cover)
    apply_eagle_cover_appearance(sim.model, COVER_MODES[cover_idx], LIVERIES[0])
    base_rgba = sim.model.geom_rgba.copy()

    srv = PartsInspectorServer()
    url = srv.start()
    if not args.no_browser:
        srv.open_browser()
    print(f"[Parts Inspector] Center-Gimbal Demo running | Inspector UI: {url}")

    ui = {
        "selected_part": "",
        "anchor_gid": -1,
        "label": "",
        "wind_on": True,
        "wind_vis": True,
        "vecs_on": False,
        "rays_on": False,
        "auto_focus": True,
        "focus_pending": False,
        "paused": False,
        "ui_pitch": 0.0,
        "ui_steer": 0.0,
        "tiled": False,
    }

    def key_cb(keycode: int) -> None:
        nonlocal cover_idx, base_rgba
        if keycode == 256:  # Esc -> clear highlight
            ui["selected_part"] = ""
            ui["rays_on"] = False
            ui["anchor_gid"], ui["label"] = apply_part_highlight(sim.model, base_rgba, "")
            ui["focus_pending"] = True
        elif keycode in (ord("d"), ord("D")):
            sim.set_swoop_request(not sim._swoop_req)
        elif keycode in (ord("t"), ord("T")):
            ui["wind_on"] = not ui["wind_on"]
            sim.data.ctrl[3] = 5.5 if ui["wind_on"] else 0.0
        elif keycode in (ord("w"), ord("W")):
            ui["wind_vis"] = not ui["wind_vis"]
        elif keycode in (ord("v"), ord("V")):
            ui["vecs_on"] = not ui["vecs_on"]
        elif keycode in (ord("l"), ord("L")):
            ui["rays_on"] = not ui["rays_on"]
        elif keycode in (ord("x"), ord("X")):
            cover_idx = (cover_idx + 1) % len(COVER_MODES)
            apply_eagle_cover_appearance(sim.model, COVER_MODES[cover_idx], LIVERIES[0])
            base_rgba = sim.model.geom_rgba.copy()
            ui["anchor_gid"], ui["label"] = apply_part_highlight(sim.model, base_rgba, ui["selected_part"])
        elif keycode == 32:
            ui["paused"] = not ui["paused"]
        elif keycode in (ord("r"), ord("R")):
            ui["ui_pitch"] = 0.0
            ui["ui_steer"] = 0.0
            sim.reset()
            sim.data.ctrl[3] = 5.5 if ui["wind_on"] else 0.0
        elif keycode == 265:  # Up
            sim.set_air_flap_latch(True)
            sim.data.ctrl[0] = min(1.0, float(sim.data.ctrl[0]) + 0.15)
        elif keycode == 264:  # Down
            sim.data.ctrl[0] = max(0.0, float(sim.data.ctrl[0]) - 0.15)
            if sim.data.ctrl[0] < 0.08:
                sim.set_air_flap_latch(False)
        elif keycode == 263:  # Left
            ui["ui_steer"] = max(-1.0, ui["ui_steer"] - 0.25)
            sim.data.ctrl[1] = ui["ui_steer"]
        elif keycode == 262:  # Right
            ui["ui_steer"] = min(+1.0, ui["ui_steer"] + 0.25)
            sim.data.ctrl[1] = ui["ui_steer"]
        elif keycode in (ord("8"), 328):
            ui["ui_pitch"] = min(1.0, ui["ui_pitch"] + 0.20)
            sim.data.ctrl[2] = ui["ui_pitch"]
        elif keycode in (ord("9"), 329):
            ui["ui_pitch"] = max(-1.0, ui["ui_pitch"] - 0.20)
            sim.data.ctrl[2] = ui["ui_pitch"]

    try:
        with mujoco.viewer.launch_passive(sim.model, sim.data, key_callback=key_cb, show_left_ui=False, show_right_ui=False) as viewer:
            with viewer.lock():
                viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_RANGEFINDER] = 0
            viewer.cam.lookat[:] = [0.0, 0.0, 0.85]
            viewer.cam.distance = 1.65
            viewer.cam.azimuth = 148.0
            viewer.cam.elevation = -14.0

            t0 = time.perf_counter()
            last_wall = t0
            last_state = 0.0
            accum = 0.0
            step_blk = sim.dt * 8
            tel = sim.step_frame(substeps=8, aero_div=4)

            while viewer.is_running():
                now = time.perf_counter()
                dt_w = min(0.04, now - last_wall)
                last_wall = now

                if (not args.no_browser) and not ui["tiled"] and (now - t0 < 5.0):
                    if _tile_split_windows():
                        ui["tiled"] = True

                for msg in srv.pop_commands():
                    cmd = str(msg.get("cmd", ""))
                    if cmd == "select_part":
                        ui["selected_part"] = str(msg.get("value", ""))
                        ui["anchor_gid"], ui["label"] = apply_part_highlight(sim.model, base_rgba, ui["selected_part"])
                        ui["rays_on"] = ui["selected_part"] in ("sensor_belly_lidar", "sensor_head_tof")
                        ui["focus_pending"] = True
                    elif cmd == "set_focus":
                        ui["auto_focus"] = bool(msg.get("value", True))
                    elif cmd == "flap":
                        sim.set_swoop_request(False)
                        sim.set_air_flap_latch(True)
                        sim.data.ctrl[0] = 0.85
                    elif cmd == "soar":
                        sim.set_swoop_request(False)
                        sim.set_air_flap_latch(False)
                        sim.data.ctrl[0] = 0.0
                    elif cmd == "bank_left":
                        sim.data.ctrl[1] = -0.80
                    elif cmd == "bank_right":
                        sim.data.ctrl[1] = +0.80
                    elif cmd == "bank_center":
                        sim.data.ctrl[1] = 0.0
                    elif cmd == "swoop":
                        sim.set_swoop_request(not sim._swoop_req)
                    elif cmd == "toggle_wind":
                        ui["wind_on"] = not ui["wind_on"]
                        sim.data.ctrl[3] = 5.5 if ui["wind_on"] else 0.0
                    elif cmd == "reset":
                        key_cb(ord("r"))

                if not ui["paused"]:
                    accum += dt_w
                    while accum >= step_blk:
                        tel = sim.step_frame(substeps=8, aero_div=4)
                        accum -= step_blk

                with viewer.lock():
                    if ui["focus_pending"] and ui["auto_focus"]:
                        ui["focus_pending"] = False
                        if ui["anchor_gid"] >= 0:
                            viewer.cam.lookat[:] = sim.data.geom_xpos[ui["anchor_gid"]]
                            viewer.cam.distance = 0.42 if ui["selected_part"] in ("sensor_imu_gnss", "sensor_pitot", "sensor_belly_lidar", "sensor_head_tof") else 0.95
                        else:
                            viewer.cam.lookat[:] = [0.0, 0.0, 0.85]
                            viewer.cam.distance = 1.65
                    viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_RANGEFINDER] = 1 if ui["rays_on"] else 0
                    viewer.user_scn.ngeom = 0
                    if ui["vecs_on"] or ui["wind_vis"]:
                        append_aero_scene_vectors(
                            viewer.user_scn,
                            sim,
                            tel,
                            show_vectors=ui["vecs_on"],
                            show_wind=ui["wind_vis"],
                            show_lidar_pts=False,
                        )
                    draw_part_label_3d(viewer.user_scn, sim.data, ui["anchor_gid"], ui["label"])
                viewer.sync()

                if now - last_state >= 0.20:
                    last_state = now
                    srv.update_state({
                        "mode": tel.mode,
                        "pitch": float(tel.pitch_deg),
                        "roll": float(tel.roll_deg),
                        "flap_hz": float(tel.flap_hz),
                        "fold_pct": float(tel.fold_pct),
                        "wind": float(sim.data.ctrl[3]),
                    })
                time.sleep(0.002)
    finally:
        srv.stop()


if __name__ == "__main__":
    main()
