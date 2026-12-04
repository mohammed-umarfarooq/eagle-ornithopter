@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_step01_motor.ps1" %*
if errorlevel 1 pause
