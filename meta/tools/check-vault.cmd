@echo off
setlocal
set "ROOT=%~dp0..\.."
set "PYTHON=%ROOT%\temp\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo Python environment is missing. See README.md setup instructions.
  exit /b 2
)
"%PYTHON%" "%~dp0check_vault.py" --root "%ROOT%" %*
exit /b %ERRORLEVEL%
