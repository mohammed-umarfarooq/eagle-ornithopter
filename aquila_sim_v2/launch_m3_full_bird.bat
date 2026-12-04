@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_m3_full_bird.ps1" %*
if errorlevel 1 pause
