@echo off
title 123 Pan - Pure API CLI
echo ============================================================
echo   123 Pan - Pure API CLI (No GUI Required)
echo ============================================================
echo.
echo This tool works standalone without the GUI application.
echo Perfect for agents, automation, and scripting.
echo.
echo Quick Start:
echo   python pan123_pure.py ls                    List files
echo   python pan123_pure.py info                  Show account
echo   python pan123_pure.py download ^<file_id^>    Download file
echo   python pan123_pure.py --json ls             JSON output
echo.
echo For help:
echo   python pan123_pure.py --help
echo.
echo ============================================================
cd /d "%~dp0"
cmd /k
