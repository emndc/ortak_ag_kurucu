@echo off
setlocal

REM Build command for Windows 11
REM If assets\logo.ico exists, it will be used automatically.

set APP_NAME=OrtakAgKurucu
set ICON_ARG=

if exist assets\logo.ico (
  set ICON_ARG=--icon assets\logo.ico
)

py -m pip install -r requirements.txt
py -m pip install pyinstaller

py -m PyInstaller --noconfirm --onefile --windowed --name %APP_NAME% %ICON_ARG% main.py

echo.
echo Build tamamlandi: dist\%APP_NAME%.exe
pause
