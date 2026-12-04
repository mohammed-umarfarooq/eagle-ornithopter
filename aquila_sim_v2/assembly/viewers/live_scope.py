"""Lightweight threaded HTTP/SSE live oscilloscope & interactive control deck.

Uses only Python standard-library ``http.server`` + native HTML5 Canvas so ZERO
third-party plotting packages are needed inside ``.venv_gpu``. Provides:
  - 6 independent multi-axis telemetry plots (Forces, Altitude, Speeds,
    Attitude, Wingbeat/Power, Foot GRF/4-Bar Pin Error) with time ticks and
    interactive hover readout
  - Live interactive flight-deck buttons and sliders posting JSON commands to
    ``POST /cmd`` for bidirectional control alongside the MuJoCo 3D viewer
  - Client-side live CSV export of buffered telemetry samples
"""

from __future__ import annotations

from collections import deque
import json
import os
from pathlib import Path
import shutil
import subprocess
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

_HTML_PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Aquila Orni-2 Live Flight Scope & Control Deck</title>
<style>
  :root {
    --bg: #080d16;
    --panel: #101724;
    --panel2: #141d2e;
    --border: #233149;
    --text: #e2e8f0;
    --muted: #8ca0bd;
    --accent: #38bdf8;
    --good: #34d399;
    --warn: #fbbf24;
    --bad: #f87171;
  }
  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; background: var(--bg); color: var(--text);
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    font-size: 12px; overflow-x: hidden;
  }
  header {
    display: flex; align-items: center; justify-content: space-between;
    flex-wrap: wrap; gap: 8px;
    padding: 8px 12px; background: #0c1320; border-bottom: 1px solid var(--border);
  }
  .title-wrap { display: flex; align-items: center; gap: 8px; }
  .dot {
    width: 9px; height: 9px; border-radius: 50%; background: var(--warn);
    box-shadow: 0 0 8px currentColor; flex-shrink: 0;
  }
  .dot.live { background: var(--good); color: var(--good); }
  .dot.dead { background: var(--bad); color: var(--bad); }
  h1 { margin: 0; font-size: 14px; font-weight: 700; letter-spacing: 0.3px; }
  .badge {
    padding: 3px 9px; border-radius: 999px; font-weight: 700; font-size: 11px;
    background: #17253d; color: var(--accent); border: 1px solid #2b456d;
    font-variant-numeric: tabular-nums;
  }
  .badge.air { background: #0d2b25; color: var(--good); border-color: #1f6b56; }
  .badge.dive { background: #38181f; color: #fb7185; border-color: #7c2d3b; }
  .badge.gw { background: #2d220d; color: var(--warn); border-color: #6b501b; }
  .toolbar {
    display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
  }
  button {
    background: #182336; color: var(--text); border: 1px solid #2c3f5e;
    border-radius: 6px; padding: 5px 9px; font-size: 11px; font-weight: 600;
    cursor: pointer; transition: background 0.12s, border-color 0.12s, transform 0.05s;
    user-select: none;
  }
  button:hover { background: #21304a; border-color: #466494; }
  button:active { transform: translateY(1px); }
  button.active { background: #0e3854; border-color: var(--accent); color: #bae6fd; }
  button.warn-active { background: #3b2a09; border-color: var(--warn); color: #fde68a; }
  button.dive-active { background: #421420; border-color: #fb7185; color: #fecdd3; }
  button.good-btn { background: #0f3229; border-color: #1c6b54; color: #a7f3d0; }

  .controls {
    display: grid; grid-template-columns: 1fr; gap: 6px;
    padding: 8px 12px; background: #0b111c; border-bottom: 1px solid var(--border);
  }
  .ctrl-row {
    display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
  }
  .slider-group {
    display: inline-flex; align-items: center; gap: 6px;
    background: var(--panel); border: 1px solid var(--border); border-radius: 6px;
    padding: 4px 8px;
  }
  .slider-group label { color: var(--muted); font-weight: 600; white-space: nowrap; }
  .slider-group input[type=range] { width: 110px; accent-color: var(--accent); cursor: pointer; }
  .slider-group span.val {
    min-width: 38px; text-align: right; font-family: ui-monospace, Consolas, monospace;
    font-weight: 700; color: var(--accent);
  }

  .kpi-strip {
    display: grid; grid-template-columns: repeat(auto-fit, minmax(126px, 1fr)); gap: 6px;
    padding: 7px 12px 2px;
  }
  .kpi {
    background: var(--panel); border: 1px solid var(--border); border-radius: 7px;
    padding: 5px 8px; min-width: 0; overflow: hidden;
  }
  .kpi .k {
    font-size: 9.5px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.35px;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .kpi .v {
    font-size: 12px; font-weight: 700; margin-top: 2px;
    font-family: ui-monospace, Consolas, monospace; font-variant-numeric: tabular-nums;
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }

  .grid {
    display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px;
    padding: 8px 12px 12px;
  }
  @media (max-width: 640px) {
    .grid { grid-template-columns: 1fr; }
  }
  .card {
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    padding: 7px 9px 6px; display: flex; flex-direction: column;
  }
  .card-head {
    display: flex; justify-content: space-between; align-items: baseline;
    gap: 6px; margin-bottom: 4px; flex-wrap: wrap;
  }
  .card-title { font-size: 11px; font-weight: 700; color: #cbd5e1; }
  .legend {
    display: flex; flex-wrap: wrap; gap: 7px; font-size: 10px; color: var(--muted);
    font-family: ui-monospace, Consolas, monospace;
  }
  .legend span { display: inline-flex; align-items: center; gap: 3px; }
  .sw { width: 8px; height: 2.5px; border-radius: 2px; display: inline-block; }
  .canvas-wrap { position: relative; width: 100%; height: 158px; }
  canvas { width: 100%; height: 100%; display: block; border-radius: 4px; cursor: crosshair; }
  .hover-tip {
    font-size: 10px; font-family: ui-monospace, Consolas, monospace;
    color: #94a3b8; min-height: 14px; padding-top: 3px; white-space: nowrap;
    overflow: hidden; text-overflow: ellipsis;
  }
</style>
</head>
<body>
<header>
  <div class="title-wrap">
    <span id="connDot" class="dot"></span>
    <h1>Aquila Orni-2 Live Telemetry</h1>
    <span id="modeBadge" class="badge">CONNECTING</span>
  </div>
  <div class="toolbar">
    <button id="btnWorld" onclick="sendCmd('toggle_world')" title="Switch between Spawn Cliff + Plain Land and Pure Flat Land">World: Spawn Cliff</button>
    <button id="btnGroundFlap" onclick="sendCmd('toggle_ground_flap')" title="Stand planted on land &amp; flap wings without walking [K]">Flap In Place [K]</button>
    <button id="btnGroundMode" onclick="sendCmd('toggle_ground_wing')" title="Toggle sprint + wing flap mode [M]">Run+Flap [M]</button>
    <button id="btnPause" onclick="sendCmd('toggle_pause')">Pause [Space]</button>
    <button onclick="sendCmd('single_step')">Step</button>
    <div class="slider-group" style="padding:3px 7px;">
      <label for="selSpeed">Speed</label>
      <select id="selSpeed" onchange="sendCmd('set_slowmo', parseFloat(this.value))"
              style="background:#141d2e;color:#e2e8f0;border:1px solid #2c3f5e;border-radius:4px;font-size:11px;padding:1px 4px;">
        <option value="0.25">0.25x</option>
        <option value="0.50">0.50x</option>
        <option value="1.00" selected>1.00x</option>
      </select>
    </div>
    <button class="good-btn" onclick="exportCsv()">Save CSV</button>
    <button onclick="sendCmd('reset')">Reset [R]</button>
  </div>
</header>

<section class="controls">
  <div class="ctrl-row">
    <div class="slider-group">
      <label for="rngThr">Motor / Thrust</label>
      <input id="rngThr" type="range" min="0" max="100" step="2" value="0"
             oninput="onThrottleInput(this.value)" />
      <span id="valThr" class="val">0%</span>
    </div>
    <button id="btnFwdRamp" onmousedown="startHold('ramp_throttle', 0.28)" onmouseup="stopHold()"
            onmouseleave="stopHold()" ontouchstart="startHold('ramp_throttle', 0.28)" ontouchend="stopHold()"
            onclick="sendCmd('ramp_throttle', 0.12)">Fwd Thrust + [Up]</button>
    <button onclick="sendCmd('set_throttle', 0.0)">Idle 0%</button>
    <button id="btnWingTakeoff" class="good-btn" onclick="sendCmd('wing_takeoff')" title="Flap wings to build thrust, lift off flat land &amp; climb naturally [U]">Takeoff (Wings) [U]</button>
    <button onclick="sendCmd('jump')" title="Spring leg takeoff leap / toggle air flap [Enter]">Leap Jump [Enter]</button>
    <button onclick="sendCmd('set_pitch', 0.85)" title="Pitch UP climb [8]">Climb [8]</button>
    <button onclick="sendCmd('set_pitch', 0.0)">Level Pitch</button>
    <button onclick="sendCmd('set_pitch', -0.90)" title="Steep pitch DOWN nose dive [9]">Nose Dive [9]</button>
    <button id="btnSwoop" onclick="sendCmd('toggle_swoop')" title="Folded M-Swoop dive [D]">M-Swoop [D]</button>
    <button onclick="sendCmd('toggle_soar')">Soar (0 Hz)</button>
    <button id="btnFlare" onclick="sendCmd('toggle_flare')">Flare [F]</button>
  </div>
  <div class="ctrl-row">
    <div class="slider-group">
      <label for="rngWind">Wind Speed</label>
      <input id="rngWind" type="range" min="0" max="8" step="0.5" value="0"
             oninput="document.getElementById('valWind').textContent=parseFloat(this.value).toFixed(1)+' m/s';sendCmd('set_wind', parseFloat(this.value))" />
      <span id="valWind" class="val">0.0 m/s</span>
    </div>
    <button id="btnWind" onclick="sendCmd('toggle_wind')" title="Toggle 3.5 m/s ridge wind breeze [T]">Wind 3.5 [T]</button>
    <button id="btnGust" onclick="sendCmd('toggle_gust')">Gust [G]</button>
    <button id="btnVectors" onclick="sendCmd('toggle_vectors')" title="Show/hide aerodynamic Lift/Thrust/Drag/Weight force arrows [V]">Vectors [V]</button>
    <button id="btnWindVis" onclick="sendCmd('toggle_wind_vis')" title="Show/hide 3D CFD airflow streamlines [W]">Wind Vis [W]</button>
    <button id="btnRays" onclick="sendCmd('toggle_lidar_rays')" title="Show/hide 3D LiDAR laser beams &amp; point cloud">LiDAR Rays</button>
    <button id="btnCover" onclick="sendCmd('toggle_cover_mode')" title="Cycle Covered Plumage -> X-Ray Cutaway -> Bare Skeleton [X]">Shell: Covered [X]</button>
    <button id="btnLivery" onclick="sendCmd('toggle_livery')" title="Switch between Golden Eagle and White-Headed Eagle plumage [Y]">Livery: Golden [Y]</button>
    <button onclick="sendCmd('cycle_cam')">Cam [C]</button>
    <button onclick="sendCmd('preset_flat_takeoff')" title="Place on flat Z=0 runway with Wing Flap active">Flat Runway Spot</button>
    <span id="statusMsg" style="color:var(--muted);margin-left:auto;">Click map below or Auto Land [L] to land autonomously.</span>
  </div>
  <div class="ctrl-row">
    <button id="btnAutoBest" class="good-btn" onclick="sendCmd('autoland_best')" title="Scan for best flat spot and land autonomously [L]">Auto Land (Best Spot) [L]</button>
    <button id="btnAutoCancel" onclick="sendCmd('autoland_cancel')">Cancel Auto</button>
    <div class="slider-group" style="padding:3px 7px;">
      <label for="inAlX">Target X</label>
      <input id="inAlX" type="number" step="5" value="90" style="width:54px;background:#141d2e;color:#e2e8f0;border:1px solid #2c3f5e;border-radius:4px;padding:1px 4px;font-size:11px;" />
      <label for="inAlY">Y</label>
      <input id="inAlY" type="number" step="5" value="0" style="width:50px;background:#141d2e;color:#e2e8f0;border:1px solid #2c3f5e;border-radius:4px;padding:1px 4px;font-size:11px;" />
      <span style="color:var(--muted);font-size:10px;">m</span>
    </div>
    <button id="btnAutoTarget" onclick="sendTargetLand()" title="Fly to typed (X, Y) coordinates and land">Land At Target</button>
    <span id="alBadge" class="badge">AUTO: OFF</span>
  </div>
</section>

<section class="kpi-strip">
  <div class="kpi"><div class="k">Air / Gnd / Vz (m/s)</div><div id="kSpd" class="v">0.0 / 0.0 / +0.0</div></div>
  <div class="kpi"><div class="k">Pos X,Y,Z &amp; AGL</div><div id="kAlt" class="v">+2.5, +0.0, 36.3 (0.3)</div></div>
  <div class="kpi"><div class="k">Pitch / Roll / Yaw</div><div id="kAtt" class="v">+0 / +0 / +0&deg;</div></div>
  <div class="kpi"><div class="k">Tail R/P/Y | Fan</div><div id="kTail" class="v">+0/+0/+0 | 0%</div></div>
  <div class="kpi"><div class="k">Wingspan / Fold</div><div id="kSpan" class="v">0.54 m / 100%</div></div>
  <div class="kpi"><div class="k">Lift / Thrust</div><div id="kAero" class="v">0.0 / 0.0 N</div></div>
  <div class="kpi"><div class="k">Net Fx / Drag</div><div id="kFx" class="v">+0.0 / 0.0 N</div></div>
  <div class="kpi"><div class="k">Wingbeat / Power</div><div id="kPwr" class="v">0.0 Hz / 0 W</div></div>
  <div class="kpi"><div class="k">Foot GRF / Pin</div><div id="kGrf" class="v">9.3 N / 0.00 mm</div></div>
  <div class="kpi"><div class="k">LiDAR AGL / Cliff</div><div id="kLidar" class="v">0.29 m / 0.0 m</div></div>
  <div class="kpi"><div class="k">Depth Fan (N/M/F/L/R)</div><div id="kFan" class="v">0.4/0.6/1.1/0.6/0.6</div></div>
  <div class="kpi"><div class="k">Pitot / Mag / Baro</div><div id="kNav" class="v">0.0 m/s | 0&deg; | 36.3m</div></div>
  <div class="kpi"><div class="k">GNSS / Touch L|R</div><div id="kTouch" class="v">2.5,0,36 | 0/0 N</div></div>
  <div class="kpi"><div class="k">Camera [C]</div><div id="kCam" class="v">DYNAMIC CHASE</div></div>
</section>

<main class="grid">
  <div class="card">
    <div class="card-head">
      <span class="card-title">1. Aerodynamic Forces (N)</span>
      <div class="legend">
        <span><i class="sw" style="background:#34d399"></i>Lift</span>
        <span><i class="sw" style="background:#38bdf8"></i>Thrust</span>
        <span><i class="sw" style="background:#fbbf24"></i>Net Fx</span>
        <span><i class="sw" style="background:#f87171"></i>Drag</span>
      </div>
    </div>
    <div class="canvas-wrap"><canvas id="cForces"></canvas></div>
    <div id="tipForces" class="hover-tip">Hover any chart to inspect exact timestamp values</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">2. Altitude Trajectory (m)</span>
      <div class="legend">
        <span><i class="sw" style="background:#60a5fa"></i>ASL</span>
        <span><i class="sw" style="background:#a78bfa"></i>AGL</span>
      </div>
    </div>
    <div class="canvas-wrap"><canvas id="cAlt"></canvas></div>
    <div id="tipAlt" class="hover-tip">&nbsp;</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">3. Airspeed & Climb Rate (m/s)</span>
      <div class="legend">
        <span><i class="sw" style="background:#22d3ee"></i>IAS</span>
        <span><i class="sw" style="background:#f472b6"></i>Vz</span>
      </div>
    </div>
    <div class="canvas-wrap"><canvas id="cSpeeds"></canvas></div>
    <div id="tipSpeeds" class="hover-tip">&nbsp;</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">4. Body Attitude (deg)</span>
      <div class="legend">
        <span><i class="sw" style="background:#fb923c"></i>Pitch</span>
        <span><i class="sw" style="background:#4ade80"></i>Roll</span>
      </div>
    </div>
    <div class="canvas-wrap"><canvas id="cAtt"></canvas></div>
    <div id="tipAtt" class="hover-tip">&nbsp;</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">5. Wingbeat (Hz) &amp; Motor Power (W)</span>
      <div class="legend">
        <span><i class="sw" style="background:#facc15"></i>Hz (L)</span>
        <span><i class="sw" style="background:#fb7185"></i>W (R)</span>
      </div>
    </div>
    <div class="canvas-wrap"><canvas id="cWingPwr"></canvas></div>
    <div id="tipWingPwr" class="hover-tip">&nbsp;</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">6. Foot GRF (N) &amp; 4-Bar Pin Error (mm)</span>
      <div class="legend">
        <span><i class="sw" style="background:#38bdf8"></i>GRF Z (L)</span>
        <span><i class="sw" style="background:#34d399"></i>Pin err (R)</span>
      </div>
    </div>
    <div class="canvas-wrap"><canvas id="cContactPin"></canvas></div>
    <div id="tipContactPin" class="hover-tip">&nbsp;</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">7. Head 3D ToF LiDAR Point Cloud</span>
      <div class="legend">
        <span><i class="sw" style="background:#ef4444"></i>Close &lt;4m</span>
        <span><i class="sw" style="background:#fbbf24"></i>Cliff/Mid</span>
        <span><i class="sw" style="background:#34d399"></i>Valley Flat</span>
      </div>
    </div>
    <div class="canvas-wrap" style="height:150px;"><canvas id="cDepth"></canvas></div>
    <div id="tipDepth" class="hover-tip">3D forward terrain point cloud (+36&deg;..-36&deg; yaw &times; -14&deg;..-52&deg; pitch)</div>
  </div>

  <div class="card">
    <div class="card-head">
      <span class="card-title">8. Interactive Landing Map &mdash; Click Any Point to Land</span>
      <div class="legend">
        <span><i class="sw" style="background:#38bdf8"></i>Eagle</span>
        <span><i class="sw" style="background:#fbbf24"></i>Target</span>
        <span><i class="sw" style="background:#475569"></i>Runway</span>
      </div>
    </div>
    <div class="canvas-wrap" style="height:150px;"><canvas id="cMap"></canvas></div>
    <div id="tipMap" class="hover-tip">Click anywhere on the map to steer and land the eagle at that (X, Y) spot</div>
  </div>
</main>

<script>
const MAX_PTS = 360;
const buf = [];
let hoverIdx = -1;
let holdTimer = null;
let sliderBusyUntil = 0;

function onThrottleInput(v) {
  sliderBusyUntil = performance.now() + 350;
  document.getElementById('valThr').textContent = Math.round(v) + '%';
  sendCmd('set_throttle', parseFloat(v) / 100.0);
}

function sendCmd(cmd, value = null) {
  fetch('/cmd', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ cmd, value })
  }).catch(() => {});
}

function startHold(cmd, val) {
  stopHold();
  sendCmd(cmd, val * 0.25);
  holdTimer = setInterval(() => sendCmd(cmd, val * 0.22), 75);
}
function stopHold() {
  if (holdTimer !== null) { clearInterval(holdTimer); holdTimer = null; }
}

function exportCsv() {
  if (!buf.length) return;
  const cols = ['t','mode','ias','vz','alt','agl','lift','thrust','net_fx','drag','pitch','roll','hz','pwr','grf_z','pin','thr','wind'];
  const lines = [cols.join(',')];
  for (const s of buf) {
    lines.push(cols.map(c => (s[c] ?? '')).join(','));
  }
  const blob = new Blob([lines.join('\n')], { type: 'text/csv' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'aquila_live_telemetry.csv';
  a.click();
  URL.revokeObjectURL(a.href);
}

const charts = [
  {
    id: 'cForces', tip: 'tipForces',
    left: [
      { key: 'lift', label: 'Lift', color: '#34d399', fmt: v => v.toFixed(1)+'N' },
      { key: 'thrust', label: 'Thrust', color: '#38bdf8', fmt: v => v.toFixed(1)+'N' },
      { key: 'net_fx', label: 'NetFx', color: '#fbbf24', fmt: v => v.toFixed(1)+'N' },
      { key: 'drag', label: 'Drag', color: '#f87171', fmt: v => v.toFixed(1)+'N' },
    ],
    right: [],
    refLines: [{ y: 9.32, color: 'rgba(148,163,184,0.45)', label: 'W=9.3N' }],
    minSpanL: 4.0,
  },
  {
    id: 'cAlt', tip: 'tipAlt',
    left: [
      { key: 'alt', label: 'ASL', color: '#60a5fa', fmt: v => v.toFixed(2)+'m' },
      { key: 'agl', label: 'AGL', color: '#a78bfa', fmt: v => v.toFixed(2)+'m' },
    ],
    right: [],
    refLines: [{ y: 36.0, color: 'rgba(56,189,248,0.28)', label: 'Cliff 36m' }],
    minSpanL: 2.0,
  },
  {
    id: 'cSpeeds', tip: 'tipSpeeds',
    left: [
      { key: 'ias', label: 'IAS', color: '#22d3ee', fmt: v => v.toFixed(2)+'m/s' },
      { key: 'vz', label: 'Vz', color: '#f472b6', fmt: v => (v>=0?'+':'')+v.toFixed(2)+'m/s' },
    ],
    right: [],
    refLines: [{ y: 0.0, color: 'rgba(148,163,184,0.35)', label: '0' }],
    minSpanL: 2.0,
  },
  {
    id: 'cAtt', tip: 'tipAtt',
    left: [
      { key: 'pitch', label: 'Pitch', color: '#fb923c', fmt: v => (v>=0?'+':'')+v.toFixed(1)+'°' },
      { key: 'roll', label: 'Roll', color: '#4ade80', fmt: v => (v>=0?'+':'')+v.toFixed(1)+'°' },
    ],
    right: [],
    refLines: [{ y: 0.0, color: 'rgba(148,163,184,0.35)', label: '0°' }],
    minSpanL: 16.0,
  },
  {
    id: 'cWingPwr', tip: 'tipWingPwr',
    left: [{ key: 'hz', label: 'Flap', color: '#facc15', fmt: v => v.toFixed(2)+'Hz' }],
    right: [{ key: 'pwr', label: 'Power', color: '#fb7185', fmt: v => v.toFixed(1)+'W' }],
    refLines: [],
    minSpanL: 4.5, clampZeroL: true,
    minSpanR: 40.0, clampZeroR: true,
  },
  {
    id: 'cContactPin', tip: 'tipContactPin',
    left: [{ key: 'grf_z', label: 'GRF', color: '#38bdf8', fmt: v => v.toFixed(1)+'N' }],
    right: [{ key: 'pin', label: 'Pin', color: '#34d399', fmt: v => v.toFixed(3)+'mm' }],
    refLines: [],
    minSpanL: 10.0, clampZeroL: true,
    minSpanR: 0.05, clampZeroR: true,
  },
];

for (const ch of charts) {
  const cv = document.getElementById(ch.id);
  cv.addEventListener('mousemove', e => {
    if (!buf.length) return;
    const rect = cv.getBoundingClientRect();
    const padL = 42, padR = ch.right.length ? 42 : 10;
    const w = Math.max(10, rect.width - padL - padR);
    const rel = Math.max(0, Math.min(1, (e.clientX - rect.left - padL) / w));
    hoverIdx = Math.round(rel * (buf.length - 1));
    renderAll();
  });
  cv.addEventListener('mouseleave', () => { hoverIdx = -1; renderAll(); });
}

function calcRange(seriesList, minSpan, clampZero) {
  let lo = Infinity, hi = -Infinity;
  for (const s of seriesList) {
    for (const p of buf) {
      const v = p[s.key];
      if (typeof v === 'number' && isFinite(v)) {
        if (v < lo) lo = v;
        if (v > hi) hi = v;
      }
    }
  }
  if (!isFinite(lo)) { lo = 0; hi = minSpan; }
  if (clampZero && lo > 0) lo = 0;
  let span = hi - lo;
  if (span < minSpan) {
    const mid = clampZero ? 0.5 * Math.max(hi, minSpan) : 0.5 * (lo + hi);
    lo = clampZero ? 0.0 : mid - 0.5 * minSpan;
    hi = clampZero ? Math.max(minSpan, hi * 1.1) : mid + 0.5 * minSpan;
  } else {
    const pad = span * 0.12;
    lo = clampZero ? Math.max(0, lo - pad) : lo - pad;
    hi = hi + pad;
  }
  return [lo, hi];
}

function drawChart(ch) {
  const cv = document.getElementById(ch.id);
  const dpr = window.devicePixelRatio || 1;
  const cssW = cv.clientWidth || 320, cssH = cv.clientHeight || 158;
  const W = Math.round(cssW * dpr), H = Math.round(cssH * dpr);
  if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
  const ctx = cv.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, cssW, cssH);

  const padL = 42, padR = ch.right.length ? 42 : 10, padT = 8, padB = 18;
  const pW = Math.max(20, cssW - padL - padR), pH = Math.max(20, cssH - padT - padB);
  const [loL, hiL] = calcRange(ch.left, ch.minSpanL || 2, ch.clampZeroL);
  const [loR, hiR] = ch.right.length ? calcRange(ch.right, ch.minSpanR || 1, ch.clampZeroR) : [0, 1];
  const yOfL = v => padT + pH * (1 - (v - loL) / Math.max(1e-9, hiL - loL));
  const yOfR = v => padT + pH * (1 - (v - loR) / Math.max(1e-9, hiR - loR));

  // Plot backdrop & horizontal grid
  ctx.fillStyle = '#090f1a';
  ctx.fillRect(padL, padT, pW, pH);
  ctx.strokeStyle = 'rgba(148,163,184,0.12)';
  ctx.lineWidth = 1;
  ctx.font = '10px ui-monospace, Consolas, monospace';
  for (let g = 0; g <= 4; g++) {
    const yy = padT + (pH * g) / 4;
    ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(padL + pW, yy); ctx.stroke();
    const vL = hiL - ((hiL - loL) * g) / 4;
    ctx.fillStyle = '#7c90ad';
    ctx.textAlign = 'right';
    ctx.fillText(Math.abs(vL) >= 100 ? vL.toFixed(0) : (Math.abs(vL) >= 10 ? vL.toFixed(1) : vL.toFixed(2)), padL - 4, yy + 3);
    if (ch.right.length) {
      const vR = hiR - ((hiR - loR) * g) / 4;
      ctx.textAlign = 'left';
      ctx.fillStyle = '#a0849c';
      ctx.fillText(vR >= 10 ? vR.toFixed(0) : vR.toFixed(2), padL + pW + 4, yy + 3);
    }
  }

  // Reference dashed lines
  ctx.save();
  ctx.setLineDash([4, 4]);
  for (const rl of ch.refLines) {
    if (rl.y >= loL && rl.y <= hiL) {
      const yy = yOfL(rl.y);
      ctx.strokeStyle = rl.color;
      ctx.beginPath(); ctx.moveTo(padL, yy); ctx.lineTo(padL + pW, yy); ctx.stroke();
      ctx.fillStyle = rl.color; ctx.textAlign = 'left';
      ctx.fillText(rl.label, padL + 4, yy - 2);
    }
  }
  ctx.restore();

  if (buf.length >= 2) {
    const t0 = buf[0].t, t1 = Math.max(t0 + 0.1, buf[buf.length - 1].t);
    const xOfIdx = i => padL + (pW * i) / (buf.length - 1);

    // X-axis time ticks
    ctx.fillStyle = '#7c90ad';
    ctx.textAlign = 'center';
    for (let k = 0; k <= 4; k++) {
      const xx = padL + (pW * k) / 4;
      const tk = t0 + ((t1 - t0) * k) / 4;
      ctx.beginPath(); ctx.strokeStyle = 'rgba(148,163,184,0.08)';
      ctx.moveTo(xx, padT); ctx.lineTo(xx, padT + pH); ctx.stroke();
      ctx.fillText(tk.toFixed(1) + 's', xx, padT + pH + 12);
    }

    // Plot series
    const plotSeries = (list, yFn) => {
      for (const s of list) {
        ctx.strokeStyle = s.color;
        ctx.lineWidth = 1.65;
        ctx.beginPath();
        for (let i = 0; i < buf.length; i++) {
          const v = buf[i][s.key];
          if (typeof v !== 'number' || !isFinite(v)) continue;
          const x = xOfIdx(i), y = Math.max(padT, Math.min(padT + pH, yFn(v)));
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
    };
    plotSeries(ch.left, yOfL);
    plotSeries(ch.right, yOfR);

    // Hover crosshair & tip
    const tipEl = document.getElementById(ch.tip);
    const idx = hoverIdx >= 0 && hoverIdx < buf.length ? hoverIdx : buf.length - 1;
    const pt = buf[idx];
    if (hoverIdx >= 0) {
      const hx = xOfIdx(idx);
      ctx.strokeStyle = 'rgba(226,232,240,0.45)';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(hx, padT); ctx.lineTo(hx, padT + pH); ctx.stroke();
    }
    const vals = [...ch.left, ...ch.right].map(s => `${s.label}:${s.fmt(Number(pt[s.key] || 0))}`).join('  ');
    tipEl.textContent = `t=${Number(pt.t || 0).toFixed(2)}s  ${vals}`;
  }
}

const trailXY = [];
let lastSample = null;
let mapBounds = { cx: 60, cy: 0, spanX: 260, spanY: 130 };

function sendTargetLand() {
  const x = parseFloat(document.getElementById('inAlX').value);
  const y = parseFloat(document.getElementById('inAlY').value);
  if (!isFinite(x) || !isFinite(y)) return;
  sendCmd('autoland_target', { x, y });
}

function drawLandingMap() {
  const canvas = document.getElementById('cMap');
  if (!canvas) return;
  const rect = canvas.getBoundingClientRect();
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = Math.max(260, Math.floor(rect.width * dpr));
  const h = Math.max(110, Math.floor(rect.height * dpr));
  if (canvas.width !== w || canvas.height !== h) {
    canvas.width = w; canvas.height = h;
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const cW = rect.width, cH = rect.height;
  ctx.clearRect(0, 0, cW, cH);

  const s = lastSample || { world: 'cliff', x: 2.5, y: 0, yaw: 0, al_active: false, al_stage: 'OFF', al_tx: 90, al_ty: 0 };
  const isFlat = s.world === 'flat';
  const spanX = 280;
  const spanY = spanX * (cH / Math.max(80, cW));
  let cx = Number(s.x || 0);
  let cy = Number(s.y || 0);
  if (s.al_active && typeof s.al_tx === 'number') {
    cx = 0.5 * (cx + s.al_tx);
    cy = 0.5 * (cy + s.al_ty);
  }
  mapBounds = { cx, cy, spanX, spanY };

  const toPxX = x => ((x - (cx - 0.5 * spanX)) / spanX) * cW;
  const toPxY = y => cH - ((y - (cy - 0.5 * spanY)) / spanY) * cH;

  ctx.fillStyle = isFlat ? '#0d1a14' : '#0b1320';
  ctx.fillRect(0, 0, cW, cH);

  // 25 m coordinate grid
  ctx.strokeStyle = 'rgba(148,163,184,0.10)';
  ctx.lineWidth = 1;
  const xStart = Math.floor((cx - 0.5 * spanX) / 25) * 25;
  const xEnd = Math.ceil((cx + 0.5 * spanX) / 25) * 25;
  const yStart = Math.floor((cy - 0.5 * spanY) / 25) * 25;
  const yEnd = Math.ceil((cy + 0.5 * spanY) / 25) * 25;
  for (let gx = xStart; gx <= xEnd; gx += 25) {
    const px = toPxX(gx);
    ctx.beginPath(); ctx.moveTo(px, 0); ctx.lineTo(px, cH); ctx.stroke();
  }
  for (let gy = yStart; gy <= yEnd; gy += 25) {
    const py = toPxY(gy);
    ctx.beginPath(); ctx.moveTo(0, py); ctx.lineTo(cW, py); ctx.stroke();
  }

  if (isFlat) {
    // Open flat runway strip (-300..+600 m, |y|<=5 m)
    const rx0 = toPxX(-300), rx1 = toPxX(600);
    const ry0 = toPxY(5), ry1 = toPxY(-5);
    ctx.fillStyle = 'rgba(100,116,139,0.28)';
    ctx.fillRect(rx0, ry0, rx1 - rx0, ry1 - ry0);
  } else {
    // Alpine Cliff plateau (-30..+4, |y|<=12) & Valley runway (+45..+225, |y|<=4.5)
    const cx0 = toPxX(-30), cx1 = toPxX(4), cy0 = toPxY(12), cy1 = toPxY(-12);
    ctx.fillStyle = 'rgba(180,155,115,0.28)';
    ctx.fillRect(cx0, cy0, cx1 - cx0, cy1 - cy0);
    ctx.strokeStyle = 'rgba(251,191,36,0.55)';
    ctx.strokeRect(cx0, cy0, cx1 - cx0, cy1 - cy0);
    const rx0 = toPxX(45), rx1 = toPxX(225), ry0 = toPxY(4.5), ry1 = toPxY(-4.5);
    ctx.fillStyle = 'rgba(100,116,139,0.34)';
    ctx.fillRect(rx0, ry0, rx1 - rx0, ry1 - ry0);
    // Perch marker
    ctx.fillStyle = '#d97706';
    ctx.fillRect(toPxX(85) - 2, toPxY(0) - 3, 4, 6);
  }

  // Flight track trail
  if (trailXY.length > 1) {
    ctx.strokeStyle = 'rgba(56,189,248,0.45)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    for (let i = 0; i < trailXY.length; i++) {
      const px = toPxX(trailXY[i][0]), py = toPxY(trailXY[i][1]);
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();
  }

  // Auto-Land target ring
  if (s.al_active || s.al_stage === 'LANDED') {
    const tx = toPxX(Number(s.al_tx || 0)), ty = toPxY(Number(s.al_ty || 0));
    const ex = toPxX(Number(s.x || 0)), ey = toPxY(Number(s.y || 0));
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = 'rgba(251,191,36,0.55)';
    ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(tx, ty); ctx.stroke();
    ctx.setLineDash([]);
    ctx.strokeStyle = s.al_stage === 'LANDED' ? '#34d399' : '#fbbf24';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(tx, ty, 7, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(tx - 10, ty); ctx.lineTo(tx + 10, ty); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(tx, ty - 10); ctx.lineTo(tx, ty + 10); ctx.stroke();
  }

  // Eagle triangle arrow
  const ex = toPxX(Number(s.x || 0)), ey = toPxY(Number(s.y || 0));
  const yawRad = -(Number(s.yaw || 0) * Math.PI) / 180;
  ctx.save();
  ctx.translate(ex, ey);
  ctx.rotate(yawRad);
  ctx.fillStyle = '#38bdf8';
  ctx.beginPath();
  ctx.moveTo(9, 0); ctx.lineTo(-6, -5); ctx.lineTo(-3, 0); ctx.lineTo(-6, 5);
  ctx.closePath(); ctx.fill();
  ctx.restore();
}

const mapEl = document.getElementById('cMap');
if (mapEl) {
  mapEl.addEventListener('click', e => {
    const rect = mapEl.getBoundingClientRect();
    const u = (e.clientX - rect.left) / Math.max(1, rect.width);
    const v = 1.0 - (e.clientY - rect.top) / Math.max(1, rect.height);
    const wx = Math.round(mapBounds.cx + (u - 0.5) * mapBounds.spanX);
    const wy = Math.round(mapBounds.cy + (v - 0.5) * mapBounds.spanY);
    document.getElementById('inAlX').value = wx;
    document.getElementById('inAlY').value = wy;
    sendCmd('autoland_target', { x: wx, y: wy });
  });
}

function drawDepthGrid() {
  const el = document.getElementById('cDepth');
  if (!el) return;
  const rect = el.getBoundingClientRect();
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  const w = Math.max(220, Math.floor(rect.width * dpr));
  const h = Math.max(110, Math.floor(rect.height * dpr));
  if (el.width !== w || el.height !== h) {
    el.width = w; el.height = h;
  }
  const ctx = el.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const cW = rect.width || 320, cH = rect.height || 150;
  ctx.fillStyle = '#070b13';
  ctx.fillRect(0, 0, cW, cH);

  const s = lastSample || (buf.length ? buf[buf.length - 1] : null);
  const pts = (s && Array.isArray(s.depth_pts)) ? s.depth_pts : [];
  const agl = s ? Math.max(0.2, Number(s.lidar_agl || 0.3)) : 0.3;

  // 3D perspective camera tilted down 22 deg from just behind the eagle looking forward (+X)
  const pitchCam = 0.38;
  const cp = Math.cos(pitchCam), sp = Math.sin(pitchCam);
  const camX = -Math.max(1.2, 0.35 * agl);
  const camZ = Math.max(0.9, 0.45 * agl + 0.7);
  const focal = Math.min(cW, cH) * 0.92;
  const proj = (px, py, pz) => {
    const dx = px - camX, dy = py, dz = pz - camZ;
    const xRot = dx * cp - dz * sp;
    const zRot = dx * sp + dz * cp;
    if (xRot <= 0.15) return null;
    const sx = cW * 0.5 - (dy / xRot) * focal;
    const sy = cH * 0.44 - (zRot / xRot) * focal;
    return [sx, sy, xRot];
  };

  // 3D ground reference grid lines at local Z = -agl
  const gzRef = -agl;
  const maxSpan = Math.min(130, Math.max(6, agl * 3.8 + 4));
  ctx.strokeStyle = 'rgba(56,189,248,0.12)';
  ctx.lineWidth = 1;
  for (let gx = 1; gx <= maxSpan; gx += Math.max(1, maxSpan / 5)) {
    const a = proj(gx, -maxSpan * 0.7, gzRef);
    const b = proj(gx, +maxSpan * 0.7, gzRef);
    if (a && b) { ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
  }
  for (let gy = -maxSpan * 0.6; gy <= maxSpan * 0.6 + 0.01; gy += Math.max(1, maxSpan * 0.3)) {
    const a = proj(0.5, gy, gzRef);
    const b = proj(maxSpan, gy, gzRef);
    if (a && b) { ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke(); }
  }

  // Eagle origin marker
  const ePt = proj(0, 0, 0);
  if (ePt) {
    ctx.fillStyle = '#38bdf8';
    ctx.beginPath(); ctx.arc(ePt[0], ePt[1], 3.5, 0, Math.PI * 2); ctx.fill();
  }

  // Project and depth-sort real 3D LiDAR points (hx, hy, hz)
  const projPts = [];
  for (let i = 0; i < pts.length; i++) {
    const p = pts[i];
    if (!Array.isArray(p) || p.length < 3) continue;
    const x = Number(p[0]), y = Number(p[1]), z = Number(p[2]);
    const pr = proj(x, y, z);
    if (!pr) continue;
    const rng = Math.hypot(x, y, z);
    const stem = proj(x, y, gzRef);
    projPts.push({ sx: pr[0], sy: pr[1], depth: pr[2], rng, x, y, z, stem });
  }
  projPts.sort((a, b) => b.depth - a.depth);

  let minR = Infinity, maxR = 0;
  for (const pt of projPts) {
    if (pt.rng < minR) minR = pt.rng;
    if (pt.rng > maxR) maxR = pt.rng;
    let col = '#34d399';
    if (pt.rng < 4.0) col = '#ef4444';
    else if (pt.z > gzRef + 1.5 || pt.rng < 20.0) col = '#fbbf24';
    if (pt.stem) {
      ctx.strokeStyle = 'rgba(148,163,184,0.22)';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(pt.stem[0], pt.stem[1]); ctx.lineTo(pt.sx, pt.sy); ctx.stroke();
    }
    const rad = Math.max(2.0, Math.min(4.8, 12.0 / Math.max(1.5, pt.depth)));
    ctx.fillStyle = col;
    ctx.beginPath(); ctx.arc(pt.sx, pt.sy, rad, 0, Math.PI * 2); ctx.fill();
  }

  const tip = document.getElementById('tipDepth');
  if (tip) {
    if (projPts.length) {
      tip.textContent = `3D Hits: ${projPts.length}/35 | Near: ${minR.toFixed(1)}m | Far: ${maxR.toFixed(1)}m | AGL: ${agl.toFixed(1)}m`;
    } else {
      tip.textContent = '3D LiDAR point cloud awaiting terrain returns...';
    }
  }
}

function renderAll() {
  for (const ch of charts) drawChart(ch);
  drawDepthGrid();
  drawLandingMap();
}

function updateHud(s) {
  lastSample = s;
  if (typeof s.x === 'number' && typeof s.y === 'number') {
    const prev = trailXY[trailXY.length - 1];
    if (!prev || Math.hypot(s.x - prev[0], s.y - prev[1]) > 0.6) {
      trailXY.push([s.x, s.y]);
      if (trailXY.length > 350) trailXY.shift();
    }
  }

  const btnWorld = document.getElementById('btnWorld');
  if (btnWorld) {
    const isFlat = s.world === 'flat';
    btnWorld.textContent = isFlat ? 'World: Pure Flat (Switch)' : 'World: Spawn Cliff + Plain (Switch)';
    btnWorld.className = isFlat ? 'good-btn' : '';
  }

  const badge = document.getElementById('modeBadge');
  badge.textContent = s.mode || 'IDLE';
  badge.className = 'badge ' + (s.mode === 'AIR_SWOOP' ? 'dive' : ((s.mode === 'GROUND_WING' || s.mode === 'GROUND_FLAP') ? 'gw' : ((s.mode || '').startsWith('AIR') ? 'air' : '')));

  const alB = document.getElementById('alBadge');
  const btnBest = document.getElementById('btnAutoBest');
  if (alB) {
    const st = s.al_stage || 'OFF';
    if (s.al_active) {
      alB.textContent = `AUTO: ${st} (${Number(s.al_dist || 0).toFixed(0)}m)`;
      alB.className = 'badge warn-active';
      if (btnBest) btnBest.className = 'warn-active';
    } else if (st === 'LANDED') {
      alB.textContent = `AUTO: LANDED (${Number(s.al_dist || 0).toFixed(1)}m)`;
      alB.className = 'badge air';
      if (btnBest) btnBest.className = 'good-btn';
    } else {
      alB.textContent = 'AUTO: OFF';
      alB.className = 'badge';
      if (btnBest) btnBest.className = 'good-btn';
    }
  }

  const btnGF = document.getElementById('btnGroundFlap');
  if (btnGF) {
    const gfOn = !!s.g_flap;
    btnGF.textContent = gfOn ? 'Flap In Place: ON [K]' : 'Flap In Place [K]';
    btnGF.className = gfOn ? 'warn-active' : '';
  }

  const btnWT = document.getElementById('btnWingTakeoff');
  if (btnWT) {
    const toOn = !!s.to_active;
    btnWT.textContent = toOn ? `Takeoff: ${s.to_stage || 'ACTIVE'} [U]` : 'Takeoff (Wings) [U]';
    btnWT.className = toOn ? 'warn-active' : 'good-btn';
  }

  const btnGW = document.getElementById('btnGroundMode');
  const gwOn = !!s.g_wing;
  btnGW.textContent = gwOn ? 'Run+Flap: ON [M]' : 'Run+Flap [M]';
  btnGW.className = gwOn ? 'warn-active' : '';

  const btnP = document.getElementById('btnPause');
  btnP.textContent = s.paused ? 'Resume [Space]' : 'Pause [Space]';
  btnP.className = s.paused ? 'active' : '';

  document.getElementById('btnSwoop').className = s.mode === 'AIR_SWOOP' ? 'dive-active' : '';
  document.getElementById('btnFlare').className = s.mode === 'AIR_FLARE' ? 'active' : '';
  const btnWind = document.getElementById('btnWind');
  if (btnWind) {
    const wOn = !!s.wind_on || (Number(s.wind || 0) > 0.1);
    btnWind.textContent = wOn ? `Wind: ${Number(s.wind || 3.5).toFixed(1)} [T]` : 'Wind 3.5 [T]';
    btnWind.className = wOn ? 'warn-active' : '';
  }
  const btnRays = document.getElementById('btnRays');
  if (btnRays && typeof s.rays_on === 'boolean') {
    btnRays.className = s.rays_on ? 'active' : '';
  }
  const btnVec = document.getElementById('btnVectors');
  if (btnVec && typeof s.vecs_on === 'boolean') {
    btnVec.className = s.vecs_on ? 'active' : '';
  }
  const btnWV = document.getElementById('btnWindVis');
  if (btnWV && typeof s.wind_vis === 'boolean') {
    btnWV.className = s.wind_vis ? 'active' : '';
  }
  if (typeof s.gust === 'boolean') document.getElementById('btnGust').className = s.gust ? 'warn-active' : '';

  const btnCov = document.getElementById('btnCover');
  if (btnCov && s.cover) {
    const covMap = { COVERED: 'Shell: Covered [X]', XRAY: 'Shell: X-Ray [X]', SKELETON: 'Shell: Skeleton [X]' };
    btnCov.textContent = covMap[s.cover] || `Shell: ${s.cover} [X]`;
    btnCov.className = s.cover === 'XRAY' ? 'active' : (s.cover === 'SKELETON' ? 'warn-active' : '');
  }
  const btnLiv = document.getElementById('btnLivery');
  if (btnLiv && s.livery) {
    btnLiv.textContent = s.livery === 'BALD' ? 'Livery: White-Head [Y]' : 'Livery: Golden [Y]';
  }

  if (typeof s.thr === 'number' && performance.now() > sliderBusyUntil) {
    const pct = Math.round(s.thr * 100);
    document.getElementById('rngThr').value = pct;
    document.getElementById('valThr').textContent = pct + '%';
  }
  if (typeof s.wind === 'number') {
    document.getElementById('rngWind').value = s.wind;
    document.getElementById('valWind').textContent = s.wind.toFixed(1) + ' m/s';
  }
  if (typeof s.slowmo === 'number') {
    document.getElementById('selSpeed').value = s.slowmo.toFixed(2);
  }

  const gndSpd = (typeof s.gnd_spd === 'number') ? s.gnd_spd : Number(s.ias || 0);
  document.getElementById('kSpd').textContent = `${Number(s.ias||0).toFixed(1)} / ${gndSpd.toFixed(1)} / ${(s.vz>=0?'+':'')}${Number(s.vz||0).toFixed(1)}`;
  const zNow = (typeof s.z === 'number') ? s.z : Number(s.alt || 0);
  document.getElementById('kAlt').textContent = `${Number(s.x||0).toFixed(1)}, ${Number(s.y||0).toFixed(1)}, ${zNow.toFixed(1)} (${Number(s.agl||0).toFixed(1)}m)`;
  document.getElementById('kAtt').textContent = `${(s.pitch>=0?'+':'')}${Number(s.pitch||0).toFixed(0)} / ${(s.roll>=0?'+':'')}${Number(s.roll||0).toFixed(0)} / ${(s.yaw>=0?'+':'')}${Number(s.yaw||0).toFixed(0)}°`;
  document.getElementById('kTail').textContent = `${Number(s.tail_r||0).toFixed(0)}/${Number(s.tail_p||0).toFixed(0)}/${Number(s.tail_y||0).toFixed(0)} | ${Number(s.tail_s||0).toFixed(0)}%`;
  document.getElementById('kSpan').textContent = `${Number(s.span||0).toFixed(2)} m / ${Number(s.fold||0).toFixed(0)}%`;
  document.getElementById('kAero').textContent = `${Number(s.lift||0).toFixed(1)} / ${Number(s.thrust||0).toFixed(1)} N`;
  document.getElementById('kFx').textContent = `${(s.net_fx>=0?'+':'')}${Number(s.net_fx||0).toFixed(1)} / ${Number(s.drag||0).toFixed(1)} N`;
  document.getElementById('kPwr').textContent = `${Number(s.hz||0).toFixed(2)} Hz / ${Number(s.pwr||0).toFixed(0)} W`;
  document.getElementById('kGrf').textContent = `${Number(s.grf_z||0).toFixed(1)} N / ${Number(s.pin||0).toFixed(3)} mm`;
  const cd = Number(s.cliff_drop || 0);
  const elLidar = document.getElementById('kLidar');
  if (elLidar) {
    elLidar.textContent = `${Number(s.lidar_agl||0).toFixed(2)} m / ${cd > 0.65 ? 'CLIFF ' : ''}${cd.toFixed(1)} m`;
    elLidar.style.color = cd > 0.65 ? '#fbbf24' : '#e2e8f0';
  }
  const elFan = document.getElementById('kFan');
  if (elFan && Array.isArray(s.lidar_fan)) {
    elFan.textContent = s.lidar_fan.map(v => (v < 0 ? '∞' : Number(v).toFixed(1))).join('/');
  }
  const elNav = document.getElementById('kNav');
  if (elNav) {
    elNav.textContent = `${Number(s.pitot||0).toFixed(1)} m/s | ${Number(s.mag_yaw||0).toFixed(0)}° | ${Number(s.baro||0).toFixed(1)}m`;
  }
  const elTouch = document.getElementById('kTouch');
  if (elTouch) {
    const gTxt = Array.isArray(s.gnss) ? `${Number(s.gnss[0]||0).toFixed(0)},${Number(s.gnss[1]||0).toFixed(0)},${Number(s.gnss[2]||0).toFixed(0)}` : '--';
    const tTxt = Array.isArray(s.touch_n) ? `${Number(s.touch_n[0]||0).toFixed(0)}/${Number(s.touch_n[1]||0).toFixed(0)} N` : '--';
    elTouch.textContent = `${gTxt} | ${tTxt}`;
  }
  document.getElementById('kCam').textContent = (s.cam || 'CHASE').split(' ')[0];
  drawDepthGrid();
}

function connect() {
  const dot = document.getElementById('connDot');
  fetch('/history').then(r => r.json()).then(d => {
    if (d && Array.isArray(d.samples) && d.samples.length) {
      for (const s of d.samples.slice(-MAX_PTS)) buf.push(s);
      updateHud(buf[buf.length - 1]);
      renderAll();
    }
  }).catch(() => {});
  if (location.search.includes('oneshot=1')) {
    dot.className = 'dot live';
    return;
  }
  const es = new EventSource('/stream');
  es.onopen = () => { dot.className = 'dot live'; };
  es.onerror = () => {
    dot.className = 'dot dead';
    es.close();
    setTimeout(connect, 900);
  };
  es.onmessage = e => {
    try {
      const s = JSON.parse(e.data);
      if (buf.length > 0 && typeof s.t === 'number' && s.t < buf[buf.length - 1].t - 0.1) {
        buf.length = 0; // simulation was reset
        trailXY.length = 0;
      } else if (buf.length > 0 && typeof s.t === 'number' && s.t <= buf[buf.length - 1].t + 1e-6) {
        updateHud(s);
        return; // skip history replay already loaded via /history
      }
      if (typeof s.t !== 'number') {
        s.t = buf.length ? buf[buf.length - 1].t + 0.02 : 0.0;
      }
      buf.push(s);
      if (buf.length > MAX_PTS) buf.shift();
      updateHud(s);
      renderAll();
    } catch (err) { console.error(err); }
  };
}
window.addEventListener('keydown', e => {
  if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) return;
  const k = (e.key || '').toLowerCase();
  const map = {
    t: 'toggle_wind', w: 'toggle_wind_vis', g: 'toggle_gust', v: 'toggle_vectors',
    x: 'toggle_cover_mode', y: 'toggle_livery', c: 'cycle_cam',
    k: 'toggle_ground_flap', u: 'wing_takeoff', m: 'toggle_ground_wing',
    d: 'toggle_swoop', f: 'toggle_flare', l: 'autoland_best', r: 'reset'
  };
  if (map[k]) { e.preventDefault(); sendCmd(map[k]); }
  else if (e.code === 'Space') { e.preventDefault(); sendCmd('toggle_pause'); }
});
window.addEventListener('resize', renderAll);
renderAll();
connect();
</script>
</body>
</html>
"""


def _find_app_browser() -> str | None:
    """Locate Edge or Chrome executable for standalone ``--app=`` window mode."""
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for cand in candidates:
        if cand and Path(cand).is_file():
            return str(cand)
    return None


class _QuietHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address) -> None:  # noqa: ARG002
        return


class LiveTelemetryScope:
    """Threaded SSE telemetry streamer and interactive command queue on loopback HTTP."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8765) -> None:
        self.host = host
        self.port = int(port)
        self._lock = threading.Lock()
        self._latest: dict | None = None
        self._history: deque[dict] = deque(maxlen=600)
        self._cmd_queue: deque[dict] = deque(maxlen=128)
        self._clients: list = []
        self._running = False
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None
        self._app_proc: subprocess.Popen | None = None

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}/"

    def start(self) -> str:
        if self._running and self._server is not None:
            return self.url

        scope = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args) -> None:  # noqa: A002
                return

            def _send_json(self, status: int, payload: dict) -> None:
                body = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self) -> None:  # noqa: N802
                if self.path.split("?", 1)[0] != "/cmd":
                    self._send_json(404, {"ok": False, "error": "not_found"})
                    return
                try:
                    n = int(self.headers.get("Content-Length", "0"))
                except ValueError:
                    n = 0
                raw = self.rfile.read(max(0, min(8192, n))) if n > 0 else b"{}"
                try:
                    msg = json.loads(raw.decode("utf-8"))
                except Exception:
                    self._send_json(400, {"ok": False, "error": "bad_json"})
                    return
                if not isinstance(msg, dict) or not msg.get("cmd"):
                    self._send_json(400, {"ok": False, "error": "missing_cmd"})
                    return
                with scope._lock:
                    scope._cmd_queue.append(msg)
                self._send_json(200, {"ok": True})

            def do_GET(self) -> None:  # noqa: N802
                path = self.path.split("?", 1)[0]
                if path in ("/", "/index.html"):
                    body = _HTML_PAGE.encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif path == "/health":
                    with scope._lock:
                        n_clients = len(scope._clients)
                        has_data = scope._latest is not None
                    self._send_json(200, {"ok": True, "clients": n_clients, "has_data": has_data})
                elif path == "/history":
                    with scope._lock:
                        items = list(scope._history)
                    self._send_json(200, {"samples": items})
                elif path == "/stream":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Connection", "keep-alive")
                    self.end_headers()

                    cond = threading.Condition()
                    q: deque[str] = deque(maxlen=64)
                    with scope._lock:
                        for old in list(scope._history)[-120:]:
                            q.append(json.dumps(old))
                        if not q and scope._latest is not None:
                            q.append(json.dumps(scope._latest))
                        scope._clients.append((cond, q))
                    try:
                        while scope._running:
                            with cond:
                                if not q:
                                    cond.wait(timeout=0.5)
                                items = list(q)
                                q.clear()
                            if not items:
                                self.wfile.write(b": keepalive\n\n")
                                self.wfile.flush()
                                continue
                            for item in items:
                                self.wfile.write(f"data: {item}\n\n".encode("utf-8"))
                            self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, OSError):
                        pass
                    finally:
                        with scope._lock:
                            try:
                                scope._clients.remove((cond, q))
                            except ValueError:
                                pass
                else:
                    self.send_error(404)

        self._running = True
        self._server = _QuietHTTPServer((self.host, self.port), _Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        return self.url

    def publish(self, sample: dict) -> None:
        if not self._running:
            return
        payload = json.dumps(sample)
        with self._lock:
            self._latest = sample
            self._history.append(sample)
            clients = list(self._clients)
        for cond, q in clients:
            with cond:
                q.append(payload)
                cond.notify_all()

    def pop_commands(self) -> list[dict]:
        """Drain and return queued UI commands posted to ``POST /cmd``."""
        with self._lock:
            if not self._cmd_queue:
                return []
            cmds = list(self._cmd_queue)
            self._cmd_queue.clear()
            return cmds

    def open_browser(self, *, prefer_app: bool = True) -> bool:
        """Open Live Scope in a clean standalone app window (Edge/Chrome) or default browser."""
        if prefer_app:
            exe = _find_app_browser()
            if exe:
                try:
                    kwargs = {}
                    if os.name == "nt":
                        kwargs["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0)
                    self._app_proc = subprocess.Popen([exe, f"--app={self.url}"], **kwargs)
                    return True
                except OSError:
                    self._app_proc = None
        return bool(webbrowser.open(self.url, new=1))

    def stop(self) -> None:
        self._running = False
        with self._lock:
            clients = list(self._clients)
            self._clients.clear()
        for cond, _ in clients:
            with cond:
                cond.notify_all()
        if self._server is not None:
            try:
                self._server.shutdown()
                self._server.server_close()
            except Exception:
                pass
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=1.5)
            self._thread = None
