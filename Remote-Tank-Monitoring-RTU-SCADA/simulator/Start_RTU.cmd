@echo off
setlocal
cd /d "%~dp0"
title TankWatch - VM loopback RTUs
echo TankWatch  /  Modbus TCP  /  Python 3.12 or 3.13
echo.
if exist ".venv\Scripts\python.exe" goto install
py -3 -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 goto usepython
py -3 -m venv .venv
if errorlevel 1 goto failed
goto install
:usepython
python -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 goto failed
python -m venv .venv
if errorlevel 1 goto failed
:install
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-index --find-links=wheels -r requirements.txt
if errorlevel 1 goto failed
echo.
".venv\Scripts\python.exe" rtu.py
goto done
:failed
echo Check Python 3.12 or 3.13 and extract the ZIP to a writable local folder.
:done
pause
