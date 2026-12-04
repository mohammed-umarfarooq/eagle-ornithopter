<#
.SYNOPSIS
Launch Step 1 Live Verification: Single Sunnysky X2830-1000KV Motor in MuJoCo 3D Viewer.
#>
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $SimRoot
$PyGpu = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"

$env:PYTHONPATH = $RepoRoot
& $PyGpu -m aquila_sim_v2.assembly.step01_motor.run_step01_motor
