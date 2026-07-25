@echo off
title 123 Pan Client
echo Starting 123 Pan...
cd /d "%~dp0"
uv run src/123pan.py
pause
