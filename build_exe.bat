@echo off
echo Building Daily Work Logger...
python -m PyInstaller --noconfirm --onefile --windowed --name "DailyWorkLogger" main.py
echo.
echo Build complete!
echo The executable is located in the "dist" folder.
pause
