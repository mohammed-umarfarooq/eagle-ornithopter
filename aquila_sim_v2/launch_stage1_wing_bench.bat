@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_stage1_wing_bench.ps1" %*
if errorlevel 1 pause
