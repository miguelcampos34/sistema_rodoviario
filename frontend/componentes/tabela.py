import tkinter as tk
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from tkinter import ttk
from typing import Callable, Optional

from interface.tema import CORES


@dataclass
class Coluna:
    chave: str
    titulo: str
    largura: int = 120
    formatador: Optional[Callable] = None  # (valor, registro) -> str
    ancora: str = "w"


def _chave_ordenacao(valor):
    if isinstance(valor, bool):
        return (1, 0, str(valor))
    if isinstance(valor, (int, float)):
        return (0, float(valor), "")
    try:
        return (0, float(Decimal(str(valor))), "")
    except (InvalidOperation, ValueError):
        return (1, 0, str(valor or "").lower())


class TabelaDados(ttk.Frame):
    """Treeview com rolagem, listras, ordenação por cabeçalho e seleção de registro."""

    def __init__(self, master, colunas, altura=14, ao_duplo_clique=None):
        super().__init__(master, style="Cartao.TFrame")
        self.colunas = colunas
        self._lista = []
        self._por_iid = {}
        self._ordem = {}
        self.tree = ttk.Treeview(self, columns=[c.chave for c in colunas], show="headings",
                                 selectmode="browse", height=altura)
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        for c in colunas:
            self.tree.heading(c.chave, text=c.titulo, anchor=c.ancora,
                              command=lambda k=c.chave: self.ordenar(k))
            self.tree.column(c.chave, width=c.largura, minwidth=60, anchor=c.ancora)
        self.tree.tag_configure("par", background=CORES["linha_par"])
        self.tree.tag_configure("impar", background="white")
        if ao_duplo_clique:
            self.tree.bind("<Double-1>", lambda _e: ao_duplo_clique())

    def carregar(self, registros):
        self._lista = list(registros)
        self._renderizar()

    def _renderizar(self):
        self.tree.delete(*self.tree.get_children())
        self._por_iid = {}
        for i, registro in enumerate(self._lista):
            valores = []
            for c in self.colunas:
                bruto = registro.get(c.chave)
                valores.append(c.formatador(bruto, registro) if c.formatador else ("" if bruto is None else bruto))
            iid = str(i)
            self.tree.insert("", "end", iid=iid, values=valores, tags=("par" if i % 2 == 0 else "impar",))
            self._por_iid[iid] = registro

    def ordenar(self, chave):
        decrescente = self._ordem.get(chave, False)
        self._lista.sort(key=lambda r: _chave_ordenacao(r.get(chave)), reverse=decrescente)
        self._ordem = {chave: not decrescente}
        self._renderizar()

    def selecionado(self):
        selecao = self.tree.selection()
        return self._por_iid.get(selecao[0]) if selecao else None

    def total(self):
        return len(self._lista)
