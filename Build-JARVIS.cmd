@echo off
cd /d "%~dp0"
py -3.11 -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
pip install -r requirements.txt || exit /b 1
pyinstaller --noconfirm --windowed --name JARVIS --add-data "ui.html;." --collect-all faster_whisper --collect-all ctranslate2 --collect-all sounddevice --collect-all _sounddevice_data app.py || exit /b 1
"%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" installer.iss || exit /b 1
certutil -hashfile release\JARVIS-Setup.exe SHA256 > release\SHA256SUMS.txt
