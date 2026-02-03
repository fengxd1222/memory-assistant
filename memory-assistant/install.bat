@echo off
REM Windows installer for Memory Assistant Plugin

cd /d "%~dp0"
python install.py
exit /b %ERRORLEVEL%
