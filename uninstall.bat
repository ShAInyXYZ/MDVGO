@echo off
REM Uninstall MD Viewer Go from Windows.

set "DEST=%LOCALAPPDATA%\MDVGO"
set "SHORTCUT=%APPDATA%\Microsoft\Windows\Start Menu\Programs\MD Viewer Go.lnk"

if exist "%DEST%" (
    rmdir /S /Q "%DEST%"
    echo Removed %DEST%.
) else (
    echo No install found at %DEST%.
)

if exist "%SHORTCUT%" (
    del /F /Q "%SHORTCUT%"
    echo Removed Start Menu shortcut.
)

echo Uninstalled MD Viewer Go.
