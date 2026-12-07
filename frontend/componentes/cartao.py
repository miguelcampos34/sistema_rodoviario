import tkinter as tk

from interface.tema import CORES, fonte


class CartaoIndicador(tk.Frame):
    """Cartão de KPI com barra colorida lateral, título, valor grande e detalhe."""

    def __init__(self, master, titulo, cor, **kw):
        super().__init__(master, bg=CORES["cartao"], highlightthickness=1,
                         highlightbackground=CORES["borda"], **kw)
        tk.Frame(self, bg=cor, width=6).pack(side="left", fill="y")
        corpo = tk.Frame(self, bg=CORES["cartao"])
        corpo.pack(fill="both", expand=True, padx=16, pady=12)
        tk.Label(corpo, text=titulo.upper(), font=fonte(9, True), fg=CORES["muted"],
                 bg=CORES["cartao"], anchor="w").pack(fill="x")
        self.valor = tk.Label(corpo, text="—", font=fonte(24, True), fg=CORES["texto"],
                              bg=CORES["cartao"], anchor="w")
        self.valor.pack(fill="x")
        self.detalhe = tk.Label(corpo, text="", font=fonte(9), fg=CORES["muted"],
                                bg=CORES["cartao"], anchor="w")
        self.detalhe.pack(fill="x")

    def definir(self, valor, detalhe=""):
        self.valor.configure(text=str(valor))
        self.detalhe.configure(text=detalhe)
