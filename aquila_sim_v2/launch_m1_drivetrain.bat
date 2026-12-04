@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_m1_drivetrain.ps1" %*
if errorlevel 1 pause
