@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_gimbal_demo.ps1" %*
if errorlevel 1 pause
