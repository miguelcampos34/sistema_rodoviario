#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
PY="${PY:-.venv/bin/python}"
[ -x "$PY" ] || PY=python3
echo "=== Testes independentes de framework ==="
"$PY" -m unittest discover -s tests -t . -v
echo "=== Testes Django/API ==="
cd backend
"$PY" manage.py makemigrations --noinput
"$PY" manage.py test companhia passageiros funcionarios onibus viagens -v 2
