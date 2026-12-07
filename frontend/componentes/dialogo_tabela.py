import tkinter as tk
from tkinter import ttk

from interface.tema import CORES, centralizar, fonte

from .tabela import TabelaDados


class DialogoTabela(tk.Toplevel):
    """Janela modal somente leitura com uma tabela (histórico, passageiros da viagem...)."""

    def __init__(self, pai, titulo, colunas, registros, subtitulo=""):
        super().__init__(pai)
        self.title(titulo)
        self.configure(bg=CORES["cartao"])
        self.transient(pai)
        corpo = tk.Frame(self, bg=CORES["cartao"], padx=20, pady=18)
        corpo.pack(fill="both", expand=True)
        tk.Label(corpo, text=titulo, font=fonte(15, True), bg=CORES["cartao"], fg=CORES["texto"], anchor="w").pack(fill="x")
        if subtitulo:
            tk.Label(corpo, text=subtitulo, font=fonte(9), bg=CORES["cartao"], fg=CORES["muted"], anchor="w").pack(fill="x")
        tabela = TabelaDados(corpo, colunas, altura=10)
        tabela.pack(fill="both", expand=True, pady=12)
        tabela.carregar(registros)
        ttk.Button(corpo, text="Fechar", style="Secundario.TButton", command=self.destroy).pack(anchor="e")
        self.bind("<Escape>", lambda _e: self.destroy())
        centralizar(self, pai)
        self.grab_set()
