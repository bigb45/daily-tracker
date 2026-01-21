@echo off
echo ==========================================
echo    Daily Work Logger - Build Process
echo ==========================================
echo.

echo [1/2] Building Main Application (DailyWorkLogger.exe)...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "DailyWorkLogger" --hidden-import "PySide6" --hidden-import "pypiwin32" main.py
if %ERRORLEVEL% NEQ 0 (
    echo Error building main app.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [2/2] Building GUI Installer (DailyWorkLogger_Installer.exe)...
echo Including: dist\DailyWorkLogger.exe
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "DailyWorkLogger_Installer" --add-data "dist/DailyWorkLogger.exe;." --hidden-import "PySide6" --hidden-import "win32com.client" installer.py
if %ERRORLEVEL% NEQ 0 (
    echo Error building installer.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ==========================================
echo             BUILD SUCCESSFUL
echo ==========================================
echo.
echo The Installer is ready:
echo    dist\DailyWorkLogger_Installer.exe
echo.
echo Share this file with your team.
echo.
pause
