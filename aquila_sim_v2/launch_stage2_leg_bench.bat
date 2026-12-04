@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_stage2_leg_bench.ps1" %*
if errorlevel 1 pause
