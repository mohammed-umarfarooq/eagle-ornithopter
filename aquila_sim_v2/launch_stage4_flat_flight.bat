@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_stage4_cliff_flight.ps1" -Flat %*
if errorlevel 1 pause
