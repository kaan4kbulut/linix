@echo off
setlocal
chcp 65001 >nul 2>nul
where pwsh >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0sbin\linixctl.ps1" %*
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sbin\linixctl.ps1" %*
)
exit /b %ERRORLEVEL%
