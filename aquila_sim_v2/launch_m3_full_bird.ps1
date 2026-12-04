<#
.SYNOPSIS
Launch Milestone 3 Live Full-Bird MuJoCo Simulation: RAVEN Walk -> Jump Takeoff -> Alpine Flight -> Flare Perch.
#>
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $SimRoot
$PyGpu = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"

$env:PYTHONPATH = $RepoRoot
& $PyGpu -m aquila_sim_v2.assembly.viewers.run_m3_full_flight
