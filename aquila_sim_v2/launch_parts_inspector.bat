@echo off
powershell.exe -NoExit -ExecutionPolicy Bypass -File "%~dp0launch_parts_inspector.ps1" %*
if errorlevel 1 pause
