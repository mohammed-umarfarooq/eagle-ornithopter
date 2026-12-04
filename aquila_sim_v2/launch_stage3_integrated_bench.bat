@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_stage3_integrated_bench.ps1" %*
if errorlevel 1 pause
