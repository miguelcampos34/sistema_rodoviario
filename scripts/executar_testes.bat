@echo off
setlocal
cd /d "%~dp0\.."
set "PY=%CD%\.venv\Scripts\python.exe"
if not exist "%PY%" (echo Execute primeiro scripts\instalar_dependencias.bat & pause & exit /b 1)
echo === Testes independentes de framework ===
"%PY%" -m unittest discover -s tests -t . -v
pushd backend
echo === Testes Django/API ===
"%PY%" manage.py makemigrations --noinput
"%PY%" manage.py test companhia passageiros funcionarios onibus viagens -v 2
popd
pause
