@echo off
REM MD Viewer Go — Windows installer
REM   - verifies Python is on PATH
REM   - pip-installs dependencies (markdown, pywebview)
REM   - copies the program to %LOCALAPPDATA%\MDVGO
REM   - creates a Start Menu shortcut

setlocal EnableDelayedExpansion

where python >nul 2>nul
if errorlevel 1 (
    echo ERROR: python is not on your PATH.
    echo Install Python 3.8+ from https://www.python.org/downloads/ and re-run.
    exit /b 1
)

echo Installing dependencies . . .
python -m pip install --user --upgrade markdown pywebview
if errorlevel 1 (
    echo Dependency install failed.
    exit /b 1
)

set "SRC=%~dp0"
set "DEST=%LOCALAPPDATA%\MDVGO"

echo Copying files to %DEST% . . .
if not exist "%DEST%" mkdir "%DEST%"
if not exist "%DEST%\Assets\MDVG_Logo" mkdir "%DEST%\Assets\MDVG_Logo"

copy /Y "%SRC%mdvgo_win.py" "%DEST%\mdvgo_win.py" >nul
copy /Y "%SRC%mdvgo.bat" "%DEST%\mdvgo.bat" >nul
copy /Y "%SRC%Assets\MDVG_Logo\MDVG_Logo.svg" "%DEST%\Assets\MDVG_Logo\MDVG_Logo.svg" >nul

set "STARTMENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs"
set "SHORTCUT=%STARTMENU%\MD Viewer Go.lnk"

echo Creating Start Menu shortcut . . .
powershell -NoProfile -Command ^
    "$s = (New-Object -ComObject WScript.Shell).CreateShortcut('%SHORTCUT%');" ^
    "$s.TargetPath = '%DEST%\mdvgo.bat';" ^
    "$s.WorkingDirectory = '%DEST%';" ^
    "$s.IconLocation = '%DEST%\Assets\MDVG_Logo\MDVG_Logo.svg';" ^
    "$s.WindowStyle = 7;" ^
    "$s.Save()"

echo.
echo Installed MD Viewer Go.
echo   files    : %DEST%
echo   shortcut : %SHORTCUT%
echo.
echo To open .md files with MDVGO from File Explorer:
echo   1. Right-click any .md file
echo   2. Open with -^> Choose another app -^> Browse
echo   3. Pick %DEST%\mdvgo.bat
echo   4. Tick "Always use this app"
echo.
echo To uninstall, delete %DEST% and the Start Menu shortcut.
