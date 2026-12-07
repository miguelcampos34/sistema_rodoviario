@echo off
setlocal
cd /d "%~dp0\.."
set "RAIZ=%CD%"

where python >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale o Python 3.9+ em https://www.python.org/downloads/ ^(marque "Add to PATH"^).
    pause & exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual...
    python -m venv .venv || (echo [ERRO] Falha ao criar o ambiente virtual. & pause & exit /b 1)
)
set "PY=%RAIZ%\.venv\Scripts\python.exe"

echo Instalando/verificando dependencias...
"%PY%" -m pip install -q -r requirements.txt || (echo [ERRO] Falha ao instalar dependencias. & pause & exit /b 1)
"%PY%" -c "import tkinter" 2>nul || (echo [ERRO] Tkinter nao disponivel. Reinstale o Python marcando "tcl/tk and IDLE". & pause & exit /b 1)

echo Preparando banco de dados...
pushd backend
"%PY%" manage.py makemigrations --noinput || (echo [ERRO] makemigrations falhou. & popd & pause & exit /b 1)
"%PY%" manage.py migrate --noinput || (echo [ERRO] migrate falhou. & popd & pause & exit /b 1)
"%PY%" manage.py check || (echo [ERRO] Configuracao do Django invalida. & popd & pause & exit /b 1)

echo Iniciando backend em http://127.0.0.1:8000 ...
start "Backend Sistema Rodoviario" /min "%PY%" manage.py runserver 127.0.0.1:8000 --noreload
popd

echo Iniciando interface...
"%PY%" frontend\main.py

echo Encerrando backend...
taskkill /FI "WINDOWTITLE eq Backend Sistema Rodoviario*" /T /F >nul 2>&1
endlocal
