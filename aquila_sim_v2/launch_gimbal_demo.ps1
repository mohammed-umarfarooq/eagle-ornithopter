<#
.SYNOPSIS
Launch Exposed-Skeleton Aquila Eagle on the Center Gimbal Lab Stand (no outdoor environment) + Split-Screen Live Scope.
#>
param(
    [switch]$NoPlots
)
$ErrorActionPreference = "Stop"
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Launcher = Join-Path $SimRoot "launch_stage4_cliff_flight.ps1"
if ($NoPlots) {
    & $Launcher -Gimbal -NoPlots @args
} else {
    & $Launcher -Gimbal @args
}
