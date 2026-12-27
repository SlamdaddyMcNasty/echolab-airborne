@echo off
cd /d "%~dp0"
if exist "dist\EchoLabAirborne\EchoLabAirborne.exe" (
    start "" "dist\EchoLabAirborne\EchoLabAirborne.exe"
) else (
    if exist ".buildlib" set "PYTHONPATH=%~dp0.buildlib"
    start "" pythonw.exe academy.py
)


