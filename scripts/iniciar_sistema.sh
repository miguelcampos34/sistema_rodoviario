#!/usr/bin/env bash
# Inicia backend Django + frontend Tkinter (Linux/macOS).
set -e
cd "$(dirname "$0")/.."
RAIZ="$(pwd)"
PYTHON="${PYTHON:-python3}"

command -v "$PYTHON" >/dev/null 2>&1 || { echo "[ERRO] Python 3 não encontrado."; exit 1; }
if [ ! -x ".venv/bin/python" ]; then
  echo "Criando ambiente virtual..."
  "$PYTHON" -m venv .venv
fi
PY="$RAIZ/.venv/bin/python"

echo "Instalando/verificando dependências..."
"$PY" -m pip install -q -r requirements.txt
"$PY" -c "import tkinter" 2>/dev/null || {
  echo "[ERRO] Tkinter não disponível. Em Debian/Ubuntu: sudo apt install python3-tk"; exit 1; }

echo "Preparando banco de dados..."
( cd backend && "$PY" manage.py makemigrations --noinput && "$PY" manage.py migrate --noinput && "$PY" manage.py check )

echo "Iniciando backend em http://127.0.0.1:8000 ..."
( cd backend && exec "$PY" manage.py runserver 127.0.0.1:8000 --noreload ) &
BACKEND_PID=$!
trap 'kill $BACKEND_PID 2>/dev/null || true' EXIT

echo "Iniciando interface..."
"$PY" frontend/main.py
