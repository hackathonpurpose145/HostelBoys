@echo off
setlocal

set "PROJECT_ROOT=%~dp0"
set "PYTHON=%PROJECT_ROOT%.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    echo Create the project environment first: py -3.12 -m venv .venv
    exit /b 1
)

pushd "%PROJECT_ROOT%"
"%PYTHON%" -m PyInstaller --clean --noconfirm "GreenShieldAI.spec"
set "BUILD_EXIT=%ERRORLEVEL%"
popd
if not "%BUILD_EXIT%"=="0" exit /b %BUILD_EXIT%

echo Executable created at dist\GreenShieldAI\GreenShieldAI.exe