@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_m2_wings_aero.ps1" %*
if errorlevel 1 pause
