"""Configuração do frontend (lida do ambiente ou do arquivo .env na raiz do projeto)."""
import os
from pathlib import Path

RAIZ_PROJETO = Path(__file__).resolve().parents[2]


def carregar_env(caminho=None):
    caminho = Path(caminho) if caminho else RAIZ_PROJETO / ".env"
    if not caminho.exists():
        return
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        chave, _, valor = linha.partition("=")
        os.environ.setdefault(chave.strip(), valor.strip().strip('"').strip("'"))


carregar_env()

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000/api").rstrip("/")
API_TOKEN = os.environ.get("API_TOKEN", "")
API_TIMEOUT = float(os.environ.get("API_TIMEOUT", "8"))
BACKEND_DIR = RAIZ_PROJETO / "backend"
