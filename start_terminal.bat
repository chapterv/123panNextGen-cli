@echo off
title 123 Pan - Interactive Terminal
echo ============================================================
echo   123 Pan - Interactive Terminal
echo ============================================================
echo.
echo This terminal will connect to the 123 Pan GUI application.
echo Make sure the GUI is running (start_with_cli.bat)
echo.
echo Commands:
echo   ls          List files
echo   cd <num>    Enter folder
echo   download <num>  Download file
echo   help        Show all commands
echo   exit        Quit terminal
echo.
echo ============================================================
cd /d "%~dp0"
uv run pan123_terminal.py
pause
