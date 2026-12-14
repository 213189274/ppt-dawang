@echo off
cd /d "%~dp0"
python -B scripts\workbench.py
if errorlevel 1 pause
