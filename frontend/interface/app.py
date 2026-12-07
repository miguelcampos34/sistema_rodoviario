"""Janela principal: menu lateral, cabeçalho, área de conteúdo e barra de status."""
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from services.api_client import (ErroAutenticacao, ErroConexao, ErroNaoEncontrado, ErroRegra, ErroServidor,
                                 ErroValidacao)
from telas.companhia import TelaCompanhia
from telas.dashboard import TelaDashboard
from telas.funcionarios import TelaFuncionarios
from telas.onibus import TelaOnibus
from telas.passageiros import TelaPassageiros
from telas.passagens import TelaPassagens
from telas.viagens import TelaViagens

from .tarefas import ExecutorTarefas
from .tema import CORES, aplicar_tema, fonte

ASSETS = Path(__file__).resolve().parent.parent / "assets"

MENU = [
    ("dashboard", "Dashboard", TelaDashboard),
    ("companhia", "Companhia", TelaCompanhia),
    ("passageiros", "Passageiros", TelaPassageiros),
    ("funcionarios", "Funcionários", TelaFuncionarios),
    ("onibus", "Ônibus", TelaOnibus),
    ("viagens", "Viagens", TelaViagens),
    ("passagens", "Passagens", TelaPassagens),
]


class AplicativoRodoviario(tk.Tk):
    def __init__(self, api, ao_encerrar=None):
        super().__init__()
        self.api = api
        self._ao_encerrar = ao_encerrar
        self.title("Gestão Rodoviária — Painel Administrativo")
        self.geometry("1320x780")
        self.minsize(1120, 680)
        aplicar_tema(self)
        self.executor = ExecutorTarefas(self)
        self.executor.tratador_erro = self.mostrar_erro
        self._imagens = {}
        self._itens = {}
        self._tela = None
        self._chave_atual = None
        self._carregar_logo()
        self._construir()
        self.protocol("WM_DELETE_WINDOW", self.encerrar)
        self.navegar("dashboard")
        self._verificar_conexao()

    # --------------------------------------------------------------- assets
    def _imagem(self, nome):
        if nome not in self._imagens:
            try:
                self._imagens[nome] = tk.PhotoImage(file=str(ASSETS / nome))
            except tk.TclError:
                self._imagens[nome] = None
        return self._imagens[nome]

    def _carregar_logo(self):
        logo = self._imagem("logo.png")
        if logo:
            self.iconphoto(True, logo)

    # --------------------------------------------------------------- layout
    def _construir(self):
        lateral = tk.Frame(self, bg=CORES["sidebar"], width=240)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        marca = tk.Frame(lateral, bg=CORES["sidebar"])
        marca.pack(fill="x", padx=18, pady=(22, 20))
        logo = self._imagem("logo.png")
        if logo:
            tk.Label(marca, image=logo, bg=CORES["sidebar"]).pack(side="left")
        textos = tk.Frame(marca, bg=CORES["sidebar"])
        textos.pack(side="left", padx=10)
        tk.Label(textos, text="Gestão", font=fonte(15, True), fg="white", bg=CORES["sidebar"], anchor="w").pack(fill="x")
        tk.Label(textos, text="RODOVIÁRIA", font=fonte(9, True), fg="#60A5FA", bg=CORES["sidebar"], anchor="w").pack(fill="x")
        for chave, rotulo, _classe in MENU:
            self._itens[chave] = self._criar_item_menu(lateral, chave, rotulo)
        rodape = tk.Frame(lateral, bg=CORES["sidebar"])
        rodape.pack(side="bottom", fill="x", padx=18, pady=16)
        self.lbl_conexao = tk.Label(rodape, text="● Verificando...", font=fonte(9, True), fg="#94A3B8",
                                    bg=CORES["sidebar"], anchor="w")
        self.lbl_conexao.pack(fill="x")
        tk.Label(rodape, text="v1.0 • Python + Django", font=fonte(8), fg="#64748B", bg=CORES["sidebar"],
                 anchor="w").pack(fill="x")

        principal = ttk.Frame(self)
        principal.pack(side="left", fill="both", expand=True)
        cab = ttk.Frame(principal)
        cab.pack(fill="x", padx=28, pady=(22, 10))
        self.lbl_titulo = ttk.Label(cab, text="", style="Titulo.TLabel")
        self.lbl_titulo.pack(anchor="w")
        self.lbl_subtitulo = ttk.Label(cab, text="", style="Sub.TLabel")
        self.lbl_subtitulo.pack(anchor="w")
        self.barra_status = tk.Label(principal, text="Pronto.", anchor="w", font=fonte(9), bg="#E2E8F0",
                                     fg=CORES["muted"], padx=14, pady=5)
        self.barra_status.pack(side="bottom", fill="x")
        self.conteudo = ttk.Frame(principal)
        self.conteudo.pack(fill="both", expand=True, padx=28, pady=(0, 14))

    def _criar_item_menu(self, pai, chave, rotulo):
        item = tk.Frame(pai, bg=CORES["sidebar"], cursor="hand2")
        item.pack(fill="x", padx=10, pady=2)
        icone = self._imagem(f"icons/{chave}.png")
        partes = []
        if icone:
            partes.append(tk.Label(item, image=icone, bg=CORES["sidebar"]))
            partes[-1].pack(side="left", padx=(12, 8), pady=10)
        texto = tk.Label(item, text=rotulo, font=fonte(11, True), fg=CORES["sidebar_texto"], bg=CORES["sidebar"], anchor="w")
        texto.pack(side="left", fill="x", expand=True, padx=(0 if icone else 14, 0), pady=10)
        partes.append(texto)

        def pintar(cor):
            item.configure(bg=cor)
            for p in partes:
                p.configure(bg=cor)

        def entrar(_e):
            if self._chave_atual != chave:
                pintar(CORES["sidebar_hover"])

        def sair(_e):
            if self._chave_atual != chave:
                pintar(CORES["sidebar"])

        for w in [item] + partes:
            w.bind("<Enter>", entrar)
            w.bind("<Leave>", sair)
            w.bind("<Button-1>", lambda _e, c=chave: self.navegar(c))
        item.pintar = pintar
        item.texto = texto
        return item

    # ------------------------------------------------------------ navegação
    def navegar(self, chave):
        classe = next(c for k, _r, c in MENU if k == chave)
        if self._tela is not None:
            self._tela.destroy()
        for k, item in self._itens.items():
            ativo = k == chave
            item.pintar(CORES["sidebar_ativo"] if ativo else CORES["sidebar"])
            item.texto.configure(fg="white" if ativo else CORES["sidebar_texto"])
        self._chave_atual = chave
        self._tela = classe(self.conteudo, self)
        self._tela.pack(fill="both", expand=True)
        self.lbl_titulo.configure(text=classe.titulo)
        self.lbl_subtitulo.configure(text=classe.subtitulo)
        self.definir_status(f"{classe.titulo} carregado.")

    # ------------------------------------------------------------- mensagens
    def definir_status(self, texto, cor=None):
        self.barra_status.configure(text=texto, fg=cor or CORES["muted"])

    def sucesso(self, mensagem):
        self.definir_status("✔ " + mensagem, CORES["sucesso"])

    def mostrar_erro(self, exc, pai=None):
        pai = pai or self
        if isinstance(exc, ErroConexao):
            self._conexao(False)
            messagebox.showerror("Backend indisponível", exc.mensagem, parent=pai)
        elif isinstance(exc, ErroAutenticacao):
            messagebox.showerror("Acesso negado", exc.mensagem, parent=pai)
        elif isinstance(exc, ErroValidacao):
            messagebox.showwarning("Dados inválidos", exc.mensagem, parent=pai)
        elif isinstance(exc, ErroRegra):
            messagebox.showwarning("Operação não permitida", exc.mensagem, parent=pai)
        elif isinstance(exc, ErroNaoEncontrado):
            messagebox.showwarning("Registro não encontrado",
                                   exc.mensagem + "\nAtualize a lista e tente novamente.", parent=pai)
        elif isinstance(exc, ErroServidor):
            messagebox.showerror("Erro no servidor", exc.mensagem, parent=pai)
        else:
            messagebox.showerror("Erro", str(getattr(exc, "mensagem", exc)), parent=pai)
        self.definir_status("✖ Operação não concluída.", CORES["perigo"])

    # -------------------------------------------------------------- conexão
    def _conexao(self, ok):
        self.lbl_conexao.configure(text="● Backend conectado" if ok else "● Backend offline",
                                   fg="#4ADE80" if ok else "#F87171")

    def _verificar_conexao(self):
        self.executor.executar(self.api.saude, self._conexao, lambda _e: self._conexao(False))
        self.after(10000, self._verificar_conexao)

    def encerrar(self):
        if self._ao_encerrar:
            self._ao_encerrar()
        self.destroy()
