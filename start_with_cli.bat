@echo off
title 123 Pan - GUI + CLI Bridge
echo ============================================================
echo   123 Pan - GUI Application with CLI Bridge
echo ============================================================
echo.
echo Starting GUI application with WebSocket bridge server...
echo CLI will connect to: ws://127.0.0.1:8765
echo.
echo Usage (open new terminal):
echo   python pan123_cli.py list
echo   python pan123_cli.py info
echo   python pan123_cli.py download ^<file_id^>
echo   python pan123_cli.py upload ^<local_path^>
echo.
echo ============================================================
cd /d "%~dp0"
uv run src/123pan.py
pause
