@echo off
title Ananya Video Lab Manager - Build Script
color 0A

echo ============================================================
echo   ANANYA VIDEO LAB MANAGER - EXE BUILD SCRIPT
echo   Ananya Video Mixing Lab, Munger, Bihar
echo ============================================================
echo.

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

echo [1/5] Python found. Installing/Updating dependencies...
pip install customtkinter==5.2.2 openpyxl==3.1.2 reportlab==4.1.0 Pillow==10.3.0 pyinstaller --quiet
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install dependencies!
    pause
    exit /b 1
)
echo       Dependencies installed OK.
echo.

echo [2/5] Cleaning previous build...
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "*.spec" del /q "*.spec"
echo       Cleaned OK.
echo.

echo [3/5] Building EXE with PyInstaller...
echo       (This may take 2-5 minutes. Please wait...)
echo.

pyinstaller ^
  --onefile ^
  --windowed ^
  --name "AnanyaVideoLabManager" ^
  --icon "assets\app_icon.ico" ^
  --add-data "assets;assets" ^
  --hidden-import customtkinter ^
  --hidden-import PIL ^
  --hidden-import PIL.Image ^
  --hidden-import PIL.ImageTk ^
  --hidden-import reportlab ^
  --hidden-import reportlab.lib ^
  --hidden-import reportlab.lib.pagesizes ^
  --hidden-import reportlab.platypus ^
  --hidden-import reportlab.lib.styles ^
  --hidden-import reportlab.lib.colors ^
  --hidden-import openpyxl ^
  --hidden-import sqlite3 ^
  --hidden-import tkinter ^
  --hidden-import tkinter.filedialog ^
  --collect-all customtkinter ^
  --collect-all PIL ^
  --noconfirm ^
  main.py

if %errorlevel% neq 0 (
    echo.
    echo [ERROR] Build FAILED! Check errors above.
    echo Common fixes:
    echo   1. Make sure assets\app_icon.ico exists
    echo   2. Try removing --icon line if icon missing
    echo   3. Run: pip install --upgrade pyinstaller
    pause
    exit /b 1
)

echo.
echo [4/5] Build Successful!
echo.

echo [5/5] Creating output package...
if not exist "dist\AnanyaVideoLabManager" mkdir "dist\AnanyaVideoLabManager"
copy "dist\AnanyaVideoLabManager.exe" "dist\AnanyaVideoLabManager\" >nul 2>&1

:: Create README in dist folder
echo Ananya Video Lab Manager v1.0.0 > "dist\AnanyaVideoLabManager\README.txt"
echo Ananya Video Mixing Lab - Munger, Bihar >> "dist\AnanyaVideoLabManager\README.txt"
echo Contact: 9204679011 >> "dist\AnanyaVideoLabManager\README.txt"
echo. >> "dist\AnanyaVideoLabManager\README.txt"
echo HOW TO USE: >> "dist\AnanyaVideoLabManager\README.txt"
echo 1. Double-click AnanyaVideoLabManager.exe to start >> "dist\AnanyaVideoLabManager\README.txt"
echo 2. Data is saved in data.db (created automatically) >> "dist\AnanyaVideoLabManager\README.txt"
echo 3. Receipts saved in 'receipts' folder >> "dist\AnanyaVideoLabManager\README.txt"
echo 4. Excel exports saved in 'exports' folder >> "dist\AnanyaVideoLabManager\README.txt"

echo.
echo ============================================================
echo   BUILD COMPLETE!
echo   EXE Location: dist\AnanyaVideoLabManager.exe
echo ============================================================
echo.

:: Ask to open dist folder
set /p OPEN="Open output folder? (Y/N): "
if /i "%OPEN%"=="Y" explorer "dist\AnanyaVideoLabManager"

pause
