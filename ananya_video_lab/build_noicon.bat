@echo off
title Ananya Video Lab Manager - Build (No Icon)
color 0A

echo ============================================================
echo   ANANYA VIDEO LAB MANAGER - BUILD (No Icon Version)
echo ============================================================
echo.

pip install customtkinter openpyxl reportlab Pillow pyinstaller --quiet

if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"

echo Building EXE... (3-5 minutes)

pyinstaller ^
  --onefile ^
  --windowed ^
  --name "AnanyaVideoLabManager" ^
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

echo.
echo Done! Check dist\ folder for AnanyaVideoLabManager.exe
pause
