@echo off
rem KirraBackup Windows build kit — double-click, normal window (not admin).
rem Winget installs Python 3.12, Inno Setup 6, .NET SDK 8, WiX 5.0.2 if missing.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build-windows.ps1"
pause
