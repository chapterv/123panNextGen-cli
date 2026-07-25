@echo off
title 123 Pan - GUI + Terminal
echo ============================================================
echo   123 Pan - GUI + Interactive Terminal
echo ============================================================
echo.
echo Step 1: Starting GUI application...
echo.
cd /d "%~dp0"
start "123 Pan GUI" uv run src/123pan.py

echo Waiting for GUI to start...
timeout /t 3 /nobreak > nul

echo.
echo Step 2: Starting Interactive Terminal...
echo.
uv run pan123_terminal.py

pause
