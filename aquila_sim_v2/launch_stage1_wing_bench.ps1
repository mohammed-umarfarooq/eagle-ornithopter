$ErrorActionPreference = "Stop"
$SimRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Split-Path -Parent $SimRoot
$Py = Join-Path $SimRoot ".venv_gpu\Scripts\python.exe"

$env:PYTHONPATH = $RepoRoot
Push-Location $RepoRoot
try {
    Write-Host "[Aquila Orni-2 Stage 1] Launching Foldable Feathered Wing Test Bench..."
    & $Py -m aquila_sim_v2.assembly.viewers.run_stage1_wing_bench
    if ($LASTEXITCODE -ne 0) {
        Read-Host "Exited with error code $LASTEXITCODE. Press Enter to close"
        exit $LASTEXITCODE
    }
} finally {
    Pop-Location
}
