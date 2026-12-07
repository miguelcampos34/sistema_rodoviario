"""Inicia o backend Django localmente quando ele não está em execução."""
import subprocess
import sys
import time
from urllib.parse import urlparse

from . import config


def _eh_local(url):
    return urlparse(url).hostname in ("127.0.0.1", "localhost")


def aguardar_backend(api, tentativas=40, intervalo=0.5):
    for _ in range(tentativas):
        if api.saude():
            return True
        time.sleep(intervalo)
    return False


def iniciar_backend_se_necessario(api):
    """Retorna (processo|None, disponivel). Só tenta iniciar se a API for local."""
    if api.saude():
        return None, True
    if not _eh_local(api.base_url):
        return None, False
    porta = urlparse(api.base_url).port or 8000
    comando = [sys.executable, "manage.py", "runserver", f"127.0.0.1:{porta}", "--noreload"]
    try:
        processo = subprocess.Popen(
            comando, cwd=str(config.BACKEND_DIR), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except OSError:
        return None, False
    if aguardar_backend(api):
        return processo, True
    processo.terminate()
    return None, False


def encerrar_backend(processo):
    if processo is not None and processo.poll() is None:
        processo.terminate()
        try:
            processo.wait(timeout=5)
        except subprocess.TimeoutExpired:
            processo.kill()
