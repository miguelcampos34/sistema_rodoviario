@echo off
setlocal
cd /d "%~dp0\.."
where python >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado. Instale o Python 3.9+ em https://www.python.org/downloads/ ^(marque "Add to PATH" e "tcl/tk"^).
    pause & exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual...
    python -m venv .venv || (echo [ERRO] Falha ao criar o ambiente virtual. & pause & exit /b 1)
)
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt || (echo [ERRO] Falha ao instalar dependencias. & pause & exit /b 1)
echo Dependencias instaladas com sucesso.
pause
