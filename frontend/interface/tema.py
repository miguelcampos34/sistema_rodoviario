"""Identidade visual do sistema: paleta, fontes e estilos ttk."""
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

CORES = {
    "sidebar": "#0F172A",
    "sidebar_hover": "#1E293B",
    "sidebar_ativo": "#2563EB",
    "sidebar_texto": "#CBD5E1",
    "fundo": "#F1F5F9",
    "cartao": "#FFFFFF",
    "borda": "#E2E8F0",
    "texto": "#0F172A",
    "muted": "#64748B",
    "primaria": "#2563EB",
    "primaria_hover": "#1D4ED8",
    "sucesso": "#16A34A",
    "perigo": "#DC2626",
    "perigo_hover": "#B91C1C",
    "alerta": "#D97706",
    "info": "#0891B2",
    "linha_par": "#F8FAFC",
    "selecao": "#DBEAFE",
}

FAMILIA = "TkDefaultFont"


def fonte(tamanho=10, negrito=False):
    return (FAMILIA, tamanho, "bold" if negrito else "normal")


def _escolher_familia(raiz):
    disponiveis = set(tkfont.families(raiz))
    for nome in ("Segoe UI", "Inter", "SF Pro Text", "Helvetica Neue", "Ubuntu", "DejaVu Sans", "Arial"):
        if nome in disponiveis:
            return nome
    return "TkDefaultFont"


def aplicar_tema(raiz):
    global FAMILIA
    FAMILIA = _escolher_familia(raiz)
    raiz.configure(bg=CORES["fundo"])
    s = ttk.Style(raiz)
    s.theme_use("clam")

    s.configure(".", background=CORES["fundo"], foreground=CORES["texto"], font=fonte(10))
    s.configure("TFrame", background=CORES["fundo"])
    s.configure("Cartao.TFrame", background=CORES["cartao"])
    s.configure("TLabel", background=CORES["fundo"], foreground=CORES["texto"])
    s.configure("Cartao.TLabel", background=CORES["cartao"])
    s.configure("Titulo.TLabel", font=fonte(20, True), foreground=CORES["texto"])
    s.configure("Sub.TLabel", font=fonte(10), foreground=CORES["muted"])
    s.configure("Secao.TLabel", font=fonte(12, True), background=CORES["cartao"])
    s.configure("Campo.TLabel", font=fonte(9, True), foreground=CORES["muted"], background=CORES["cartao"])
    s.configure("Ajuda.TLabel", font=fonte(8), foreground=CORES["muted"], background=CORES["cartao"])

    def botao(nome, fundo, hover, texto="white"):
        s.configure(nome, background=fundo, foreground=texto, font=fonte(10, True),
                    padding=(14, 8), borderwidth=0, focuscolor=fundo)
        s.map(nome, background=[("disabled", CORES["borda"]), ("active", hover)],
              foreground=[("disabled", CORES["muted"])])

    botao("TButton", CORES["primaria"], CORES["primaria_hover"])
    botao("Primario.TButton", CORES["primaria"], CORES["primaria_hover"])
    botao("Perigo.TButton", CORES["perigo"], CORES["perigo_hover"])
    botao("Sucesso.TButton", CORES["sucesso"], "#15803D")
    botao("Secundario.TButton", "#E2E8F0", "#CBD5E1", CORES["texto"])

    s.configure("TEntry", fieldbackground="white", bordercolor=CORES["borda"], padding=7)
    s.configure("TCombobox", fieldbackground="white", bordercolor=CORES["borda"], padding=6, arrowsize=14)
    s.map("TCombobox", fieldbackground=[("readonly", "white")])
    s.configure("TCheckbutton", background=CORES["cartao"], font=fonte(10))

    s.configure("Treeview", background="white", fieldbackground="white", rowheight=32,
                borderwidth=0, font=fonte(10))
    s.configure("Treeview.Heading", background="#E8EEF6", foreground=CORES["texto"],
                font=fonte(10, True), padding=(8, 8), relief="flat")
    s.map("Treeview", background=[("selected", CORES["selecao"])], foreground=[("selected", CORES["texto"])])
    s.map("Treeview.Heading", background=[("active", "#D8E2EF")])

    s.configure("TNotebook", background=CORES["fundo"], borderwidth=0, tabmargins=(0, 4, 0, 0))
    s.configure("TNotebook.Tab", padding=(18, 9), font=fonte(10, True), background="#E2E8F0",
                foreground=CORES["muted"])
    s.map("TNotebook.Tab", background=[("selected", CORES["cartao"])],
          foreground=[("selected", CORES["primaria"])])
    s.configure("Vertical.TScrollbar", background="#CBD5E1", troughcolor=CORES["fundo"], borderwidth=0)
    s.configure("Horizontal.TScrollbar", background="#CBD5E1", troughcolor=CORES["fundo"], borderwidth=0)
    return s


def centralizar(janela, pai=None):
    janela.update_idletasks()
    w, h = janela.winfo_reqwidth(), janela.winfo_reqheight()
    if pai is not None:
        x = pai.winfo_rootx() + (pai.winfo_width() - w) // 2
        y = pai.winfo_rooty() + (pai.winfo_height() - h) // 2
    else:
        x = (janela.winfo_screenwidth() - w) // 2
        y = (janela.winfo_screenheight() - h) // 2
    janela.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def cartao(master, **kw):
    """Frame branco com borda sutil."""
    return tk.Frame(master, bg=CORES["cartao"], highlightthickness=1,
                    highlightbackground=CORES["borda"], **kw)
