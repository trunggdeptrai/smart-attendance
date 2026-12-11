@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Chua co moi truong .venv.
    echo Chay setup_windows.bat de cai dat Python packages truoc.
    exit /b 1
)

".venv\Scripts\python.exe" check_environment.py
if errorlevel 1 (
    echo.
    echo Kiem tra that bai. Hay xem huong dan trong INSTALL_WINDOWS.md.
    exit /b 1
)

rem Loi tat Desktop mo thang trang ung dung cho lan sau (loi o buoc nay khong chan ung dung)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup\tao_loi_tat.ps1" -Root "%~dp0." 2>nul

".venv\Scripts\python.exe" -m streamlit run "%~dp0app.py"
if errorlevel 1 exit /b 1
