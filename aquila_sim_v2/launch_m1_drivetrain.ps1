<#
.SYNOPSIS
Launch Milestone 1 Interactive Lab Viewer: Dual Motors + 24:1 Involute Spur Gears + Closed-Loop 4-Bar Flapping Drive.
#>
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $SimRoot
$PyGpu = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"

$env:PYTHONPATH = $RepoRoot
& $PyGpu -m aquila_sim_v2.assembly.viewers.run_m1_drivetrain
