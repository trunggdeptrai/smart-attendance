@echo off
rem Loi tat "Smart Attendance" tren Desktop tro vao tep nay.
rem Kiem tra bang 127.0.0.1 (PowerShell 5.1 hoi "localhost" qua IPv6 truoc, bi qua thoi gian).
rem Ung dung dang chay: chi mo trang http://localhost:8501. Chua chay: bat ung dung (tu mo trang).
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest http://127.0.0.1:8501/_stcore/health -UseBasicParsing -TimeoutSec 3 | Out-Null; exit 0 } catch { exit 1 }"
if not errorlevel 1 (
    start "" "http://localhost:8501"
    exit /b 0
)
start "Smart Attendance - giu cua so nay mo trong luc dung" /min "%~dp0run.bat"
