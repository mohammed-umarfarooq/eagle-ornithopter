# Project Aquila Orni-2 — Clean Self-Contained Simulator Removal Script
# Safely removes ONLY aquila_sim_v2\ (code, .venv, .cache, node_modules, assets, renders, logs).
# Leaves Eagle_Ornithopter_Week1\ and all root research documents completely untouched.

param(
    [switch]$Force
)

$TargetDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "Aquila Orni-2 Clean Uninstaller" -ForegroundColor Cyan
Write-Host "Target sandbox directory: $TargetDir" -ForegroundColor Yellow

if (-not $Force) {
    $confirm = Read-Host "This will permanently delete $TargetDir and all installed packages inside it. Type YES to confirm"
    if ($confirm -ne "YES") {
        Write-Host "Cancelled. Nothing was deleted." -ForegroundColor Green
        exit 0
    }
}

# Remove all subdirectories and files inside aquila_sim_v2 except this script first, then remove parent if empty
Get-ChildItem -Force -Path $TargetDir | Where-Object { $_.Name -ne "cleanup_aquila_sim.ps1" } | ForEach-Object {
    Remove-Item -LiteralPath $_.FullName -Recurse -Force -ErrorAction Stop
}

Write-Host "Removed all simulator files, .venv, .cache, node_modules, assets, and logs." -ForegroundColor Green
Write-Host "You can now delete $TargetDir itself if desired." -ForegroundColor Gray
