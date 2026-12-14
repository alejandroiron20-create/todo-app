@echo off
rem Double click: runs the Docker verification (Docker Desktop must be open)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0verify-docker.ps1"
pause
