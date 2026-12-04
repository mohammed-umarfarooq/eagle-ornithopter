<#
.SYNOPSIS
Launch Milestone 2 Interactive Lab Viewer: Full 0.950 kg Wings, Sliding 3S Battery & Unsteady Aero on Gimbal Post.
#>
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $SimRoot
$PyGpu = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"

$env:PYTHONPATH = $RepoRoot
& $PyGpu -m aquila_sim_v2.assembly.viewers.run_m2_wings_aero
