<#
.SYNOPSIS
Launch the standalone Interactive Parts Inspector & Center-Gimbal Lab Demo.
#>
param(
    [switch]$NoBrowser
)
$ErrorActionPreference = "Stop"
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$PyGpu = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"
$env:PYTHONPATH = (Split-Path -Parent $SimRoot)
$ExtraArgs = @()
if ($NoBrowser) { $ExtraArgs += "--no-browser" }
& $PyGpu -m aquila_sim_v2.assembly.viewers.run_parts_inspector @ExtraArgs @args
