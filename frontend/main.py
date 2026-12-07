"""Ponto de entrada do frontend Tkinter."""
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

sys.path.insert(0, str(Path(__file__).resolve().parent))

from interface.app import AplicativoRodoviario  # noqa: E402
from services.api_client import ApiClient  # noqa: E402
from services.backend_local import encerrar_backend, iniciar_backend_se_necessario  # noqa: E402


def main():
    api = ApiClient()
    processo, disponivel = iniciar_backend_se_necessario(api)
    if not disponivel:
        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(
            "Backend indisponível",
            f"Não foi possível conectar ao backend em {api.base_url}.\n\n"
            "Inicie-o com scripts/iniciar_sistema (ou 'python manage.py runserver' na pasta backend) "
            "e abra o sistema novamente.")
        raiz.destroy()
        return 1
    app = AplicativoRodoviario(api, ao_encerrar=lambda: encerrar_backend(processo))
    app.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
