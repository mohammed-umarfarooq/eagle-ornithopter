"""
Aquila Orni-2 — GPU-Accelerated View Recorder
- Chrome launched WITH GPU (WebGPU/WebGL2 active, RTX 4050)
- ffmpeg encodes with h264_nvenc (NVIDIA hardware encoder)
- 4 views × ~8 s each → MP4s in aquila_sim_v2/renders/

Usage:
    python record_views.py
"""
import asyncio
import base64
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.request

# ── pip-install websockets into venv if needed ────────────────────────────────
try:
    import websockets
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "websockets"])
    import websockets

# ── Paths ────────────────────────────────────────────────────────────────────
ROOT    = pathlib.Path(__file__).resolve().parents[2]          # eagle/
RENDERS = ROOT / "aquila_sim_v2" / "renders"
RENDERS.mkdir(parents=True, exist_ok=True)

FFMPEG = (
    r"C:\Users\moham\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe"
    r"\ffmpeg-9.0.1-essentials_build\bin\ffmpeg.EXE"
)

SIM_URL       = "http://127.0.0.1:8000"
DEVTOOLS_PORT = 9231          # separate port; 9229/9230 may be in use
FPS           = 15            # capture rate (GPU Chrome renders quickly)
DURATION      = {             # seconds of video per view
    "flight":  9,
    "xray":    7,
    "airflow": 7,
    "fpv":     7,
}

VIEWS = [
    ("flight",  "1", "video_01_flight.mp4"),
    ("xray",    "2", "video_02_xray.mp4"),
    ("airflow", "3", "video_03_airflow.mp4"),
    ("fpv",     "4", "video_04_fpv.mp4"),
]

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Users\moham\AppData\Local\Google\Chrome\Application\chrome.exe",
]

CHROME_PROFILE = ROOT / "aquila_sim_v2" / ".cache" / "chrome_gpu_prof"


def find_chrome() -> str:
    for p in CHROME_CANDIDATES:
        if os.path.isfile(p):
            return p
    raise FileNotFoundError("Chrome not found")


# ── CDP helpers ──────────────────────────────────────────────────────────────
async def get_ws_url(port: int, retries: int = 40) -> str:
    for _ in range(retries):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2) as r:
                pages = json.loads(r.read())
                for page in pages:
                    if page.get("type") == "page":
                        return page["webSocketDebuggerUrl"]
                if pages:
                    return pages[0]["webSocketDebuggerUrl"]
        except Exception:
            pass
        await asyncio.sleep(0.5)
    raise RuntimeError(f"Could not reach Chrome DevTools on port {port}")


_msg_id = 0
def next_id() -> int:
    global _msg_id
    _msg_id += 1
    return _msg_id


async def cdp(ws, method: str, params: dict | None = None) -> dict:
    mid = next_id()
    await ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
    while True:
        raw = await asyncio.wait_for(ws.recv(), timeout=30)
        msg = json.loads(raw)
        if msg.get("id") == mid:
            return msg


async def screenshot_png(ws) -> bytes:
    res = await cdp(ws, "Page.captureScreenshot",
                    {"format": "png", "captureBeyondViewport": False})
    data = res.get("result", {}).get("data", "")
    return base64.b64decode(data) if data else b""


async def key_tap(ws, code: str, key: str, vk: int):
    await cdp(ws, "Input.dispatchKeyEvent",
              {"type": "keyDown", "code": code, "key": key, "windowsVirtualKeyCode": vk})
    await asyncio.sleep(0.05)
    await cdp(ws, "Input.dispatchKeyEvent",
              {"type": "keyUp",   "code": code, "key": key, "windowsVirtualKeyCode": vk})


async def key_press_hold(ws, code: str, key: str, vk: int, hold: float):
    await cdp(ws, "Input.dispatchKeyEvent",
              {"type": "keyDown", "code": code, "key": key, "windowsVirtualKeyCode": vk})
    await asyncio.sleep(hold)
    await cdp(ws, "Input.dispatchKeyEvent",
              {"type": "keyUp",   "code": code, "key": key, "windowsVirtualKeyCode": vk})


# ── ffmpeg NVENC stitch ──────────────────────────────────────────────────────
def stitch_nvenc(frames_dir: pathlib.Path, out_mp4: pathlib.Path, fps: int):
    cmd = [
        FFMPEG, "-y",
        "-framerate", str(fps),
        "-i",         str(frames_dir / "frame_%04d.png"),
        "-vf",        "scale=1280:720:flags=lanczos",
        # GPU encode
        "-c:v",       "h264_nvenc",
        "-preset",    "p4",          # quality preset (p1=fast … p7=quality)
        "-rc",        "vbr",
        "-cq",        "19",          # constant quality (lower = better)
        "-b:v",       "0",
        "-pix_fmt",   "yuv420p",
        str(out_mp4),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        # fallback to libx264 if NVENC fails for some reason
        print("  ⚠ NVENC failed, falling back to libx264")
        cmd2 = [
            FFMPEG, "-y",
            "-framerate", str(fps),
            "-i",         str(frames_dir / "frame_%04d.png"),
            "-vf",        "scale=1280:720:flags=lanczos",
            "-c:v",       "libx264",
            "-pix_fmt",   "yuv420p",
            "-crf",       "18",
            "-preset",    "fast",
            str(out_mp4),
        ]
        r2 = subprocess.run(cmd2, capture_output=True, text=True)
        if r2.returncode != 0:
            print("  ffmpeg stderr:", r2.stderr[-500:])
    else:
        kb = out_mp4.stat().st_size // 1024
        print(f"  ✓ GPU encoded {out_mp4.name}  ({kb} KB)")


# ── per-view capture ─────────────────────────────────────────────────────────
async def record_view(ws, view_key: str, digit: str, out_mp4: pathlib.Path):
    dur   = DURATION[view_key]
    total = int(dur * FPS)
    ivl   = 1.0 / FPS

    frames_dir = out_mp4.parent / f"_frames_{view_key}"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True)

    # Switch view
    await key_tap(ws, f"Digit{digit}", digit, 48 + int(digit))
    await asyncio.sleep(1.8)   # transition + first real render

    # For flight view: throttle up briefly with Shift, then bank with arrow
    if view_key == "flight":
        asyncio.ensure_future(key_press_hold(ws, "ShiftLeft", "Shift", 16, 1.5))
        await asyncio.sleep(0.3)

    mid = total // 2

    print(f"  Capturing {total} frames @ {FPS} fps …", flush=True)
    for i in range(total):
        t0 = time.monotonic()

        # Mid-flight: bank left with ArrowLeft for dramatic shot
        if view_key == "flight" and i == mid:
            asyncio.ensure_future(key_press_hold(ws, "ArrowLeft", "ArrowLeft", 37, 1.2))
        # FPV: pitch up briefly mid-way
        if view_key == "fpv" and i == mid:
            asyncio.ensure_future(key_press_hold(ws, "ArrowUp", "ArrowUp", 38, 1.0))

        png = await screenshot_png(ws)
        if png:
            (frames_dir / f"frame_{i:04d}.png").write_bytes(png)
        else:
            # duplicate last frame
            last = frames_dir / f"frame_{max(0, i-1):04d}.png"
            if last.exists():
                shutil.copy(last, frames_dir / f"frame_{i:04d}.png")

        elapsed = time.monotonic() - t0
        wait = max(0.0, ivl - elapsed)
        if wait > 0:
            await asyncio.sleep(wait)

    print(f"  Stitching → {out_mp4.name} (NVENC h264) …", flush=True)
    stitch_nvenc(frames_dir, out_mp4, FPS)
    shutil.rmtree(frames_dir, ignore_errors=True)


# ── main ─────────────────────────────────────────────────────────────────────
async def main():
    chrome = find_chrome()
    print(f"Chrome  : {chrome}")
    print(f"Sim URL : {SIM_URL}")
    print(f"Encoder : h264_nvenc (RTX 4050)", flush=True)

    CHROME_PROFILE.mkdir(parents=True, exist_ok=True)

    # GPU-enabled headless Chrome (WebGPU + WebGL2 active)
    args = [
        chrome,
        f"--remote-debugging-port={DEVTOOLS_PORT}",
        "--headless=new",
        # GPU ON — no --disable-gpu
        "--enable-features=Vulkan,UseSkiaRenderer,WebGPU",
        "--use-angle=d3d11",
        "--use-gl=angle",
        "--enable-unsafe-webgpu",
        "--ignore-gpu-blocklist",
        "--no-sandbox",
        "--window-size=1280,720",
        f"--user-data-dir={CHROME_PROFILE}",
        "--disable-web-security",
        "--allow-running-insecure-content",
        "--autoplay-policy=no-user-gesture-required",
        SIM_URL,
    ]
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Chrome PID {proc.pid} — waiting for DevTools …", flush=True)

    try:
        ws_url = await get_ws_url(DEVTOOLS_PORT)
        print(f"WS      : {ws_url}", flush=True)

        async with websockets.connect(ws_url, max_size=80 * 1024 * 1024) as ws:
            await cdp(ws, "Page.enable")
            await cdp(ws, "Runtime.enable")
            await cdp(ws, "Input.enable")

            # Set viewport 1280×720
            await cdp(ws, "Emulation.setDeviceMetricsOverride",
                      {"width": 1280, "height": 720,
                       "deviceScaleFactor": 1, "mobile": False})

            print("Waiting 6 s for simulator + GLB to load …", flush=True)
            await asyncio.sleep(6)

            outputs = []
            for view_key, digit, mp4_name in VIEWS:
                print(f"\n── {mp4_name} ──", flush=True)
                out = RENDERS / mp4_name
                await record_view(ws, view_key, digit, out)
                outputs.append(out)

            print("\n═══ Done ═══", flush=True)
            for p in outputs:
                try:
                    kb = p.stat().st_size // 1024
                    print(f"  {p.name}  {kb} KB")
                except FileNotFoundError:
                    print(f"  {p.name}  MISSING")

    finally:
        proc.terminate()
        print("Chrome closed.", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
