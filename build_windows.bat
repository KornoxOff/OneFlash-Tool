@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt pyinstaller
py -m PyInstaller --noconfirm --clean --windowed --name OneFlashTool --collect-all PySide6 main.py
echo.
echo Build termine. Executable : dist\OneFlashTool\OneFlashTool.exe
pause
