<#
.SYNOPSIS
Launch Stage 4 Flight Simulator (Alpine Cliff default, or -Flat for Full Flat Land with zero trees/mountains) + Split-Screen Live Scope.
Pass -Flat to open straight onto Pure Flat Land; Alpine Cliff (Z = 36.0 m) remains default. Pass -NoPlots to skip browser scope.
#>
param(
    [switch]$OpenPlots,
    [switch]$NoPlots,
    [switch]$Flat,
    [switch]$Gimbal
)
$ErrorActionPreference = "Stop"
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyGpu = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"
$env:PYTHONPATH = (Split-Path -Parent $SimRoot)
$ExtraArgs = @()
if ($NoPlots) { $ExtraArgs += "--no-plots" } elseif ($OpenPlots) { $ExtraArgs += "--open-plots" }
if ($Gimbal) { $ExtraArgs += "--gimbal" } elseif ($Flat) { $ExtraArgs += "--flat" }
& $PyGpu -m aquila_sim_v2.assembly.viewers.run_stage4_cliff_flight @ExtraArgs @args
