@echo off
REM Wrapper for MD Viewer Go on Windows.
REM Drop this on your PATH (or call install.bat to do it for you).
setlocal
set "SCRIPT_DIR=%~dp0"
pythonw "%SCRIPT_DIR%mdvgo_win.py" %*
