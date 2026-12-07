"""Tela genérica de CRUD (pesquisa, filtros, tabela, cadastro, edição e exclusão)."""
import tkinter as tk
from dataclasses import dataclass, field
from tkinter import messagebox, ttk
from typing import List, Tuple

from componentes.conversao import normalizar_busca
from componentes.formulario import DialogoFormulario
from componentes.tabela import TabelaDados
from interface.tema import CORES, cartao, fonte


@dataclass
class Filtro:
    chave: str
    rotulo: str
    opcoes: List[Tuple[str, str]] = field(default_factory=list)  # [(valor, rótulo)]


@dataclass
class Acao:
    rotulo: str
    metodo: str  # nome do método da tela que recebe o registro selecionado
    estilo: str = "Secundario.TButton"
    exige_selecao: bool = True


def rotulo_padrao(registro):
    return str(registro.get("nome") or registro.get("numero") or registro.get("id"))


class TelaCRUD(ttk.Frame):
    recurso = ""
    nome_singular = "registro"
    colunas = []
    campos = []
    filtros: List[Filtro] = []
    acoes: List[Acao] = []
    pode_criar = True
    pode_editar = True
    pode_excluir = True
    texto_novo = None

    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self._vars_filtro = {}
        self._construir()
        self.atualizar()

    # ------------------------------------------------------------ atalhos
    @property
    def api(self):
        return self.app.api

    @property
    def executor(self):
        return self.app.executor

    # ------------------------------------------------------------- layout
    def _construir(self):
        topo = cartao(self)
        topo.pack(fill="x", pady=(0, 10))
        linha1 = tk.Frame(topo, bg=CORES["cartao"])
        linha1.pack(fill="x", padx=14, pady=(12, 6))
        self.var_busca = tk.StringVar()
        entrada = ttk.Entry(linha1, textvariable=self.var_busca, width=32)
        entrada.pack(side="left")
        entrada.bind("<Return>", lambda _e: self.atualizar())
        ttk.Button(linha1, text="Pesquisar", style="Primario.TButton", command=self.atualizar).pack(side="left", padx=(8, 4))
        ttk.Button(linha1, text="Limpar", style="Secundario.TButton", command=self.limpar_filtros).pack(side="left")
        for filtro in self.filtros:
            tk.Label(linha1, text=filtro.rotulo, bg=CORES["cartao"], fg=CORES["muted"], font=fonte(9, True)).pack(
                side="left", padx=(18, 4))
            var = tk.StringVar(value=filtro.opcoes[0][1])
            combo = ttk.Combobox(linha1, textvariable=var, values=[r for _v, r in filtro.opcoes],
                                 state="readonly", width=16)
            combo.pack(side="left")
            combo.bind("<<ComboboxSelected>>", lambda _e: self.atualizar())
            self._vars_filtro[filtro.chave] = (var, {r: v for v, r in filtro.opcoes}, filtro.opcoes[0][1])

        linha2 = tk.Frame(topo, bg=CORES["cartao"])
        linha2.pack(fill="x", padx=14, pady=(0, 12))
        if self.pode_criar:
            ttk.Button(linha2, text=self.texto_novo or f"＋ Novo {self.nome_singular}", style="Sucesso.TButton",
                       command=self.novo).pack(side="left", padx=(0, 6))
        if self.pode_editar:
            ttk.Button(linha2, text="✎ Editar", style="Primario.TButton", command=self.editar).pack(side="left", padx=(0, 6))
        if self.pode_excluir:
            ttk.Button(linha2, text="✖ Excluir", style="Perigo.TButton", command=self.excluir).pack(side="left", padx=(0, 6))
        for acao in self.acoes:
            ttk.Button(linha2, text=acao.rotulo, style=acao.estilo,
                       command=lambda a=acao: self._disparar(a)).pack(side="left", padx=(0, 6))
        ttk.Button(linha2, text="⟳ Atualizar", style="Secundario.TButton", command=self.atualizar).pack(side="right")

        corpo = cartao(self)
        corpo.pack(fill="both", expand=True)
        self.tabela = TabelaDados(
            corpo, self.colunas, altura=12,
            ao_duplo_clique=self.editar if self.pode_editar else None,
        )
        self.tabela.pack(fill="both", expand=True, padx=1, pady=1)
        self.lbl_total = tk.Label(self, text="", bg=CORES["fundo"], fg=CORES["muted"], font=fonte(9), anchor="w")
        self.lbl_total.pack(fill="x", pady=(6, 0))

    # ------------------------------------------------------------ consulta
    def limpar_filtros(self):
        self.var_busca.set("")
        for var, _mapa, padrao in self._vars_filtro.values():
            var.set(padrao)
        self.atualizar()

    def parametros(self):
        params = {"search": normalizar_busca(self.var_busca.get())}
        for chave, (var, mapa, _padrao) in self._vars_filtro.items():
            params[chave] = mapa.get(var.get(), "")
        return params

    def atualizar(self):
        params = self.parametros()
        self.executor.executar(lambda: self.api.listar(self.recurso, **params), self._preencher)

    def _preencher(self, registros):
        self.tabela.carregar(registros)
        n = len(registros)
        self.lbl_total.configure(text=f"{n} registro{'s' if n != 1 else ''} encontrado{'s' if n != 1 else ''}")

    # --------------------------------------------------------------- seleção
    def selecionado(self, mensagem=None):
        registro = self.tabela.selecionado()
        if registro is None:
            messagebox.showinfo("Selecione um registro",
                                mensagem or f"Selecione um {self.nome_singular} na tabela primeiro.",
                                parent=self.winfo_toplevel())
        return registro

    def _disparar(self, acao):
        registro = self.selecionado() if acao.exige_selecao else None
        if acao.exige_selecao and registro is None:
            return
        getattr(self, acao.metodo)(registro)

    # ------------------------------------------------------------------ CRUD
    def novo(self):
        self.abrir_formulario(None)

    def editar(self):
        registro = self.selecionado()
        if registro is None:
            return
        ok, motivo = self.pode_editar_registro(registro)
        if not ok:
            messagebox.showwarning("Edição não permitida", motivo, parent=self.winfo_toplevel())
            return
        self.abrir_formulario(registro)

    def pode_editar_registro(self, registro):
        return True, ""

    def preparar_payload(self, dados, registro):
        return dados

    def abrir_formulario(self, registro):
        titulo = f"Editar {self.nome_singular}" if registro else f"Novo {self.nome_singular}"

        def funcao(dados):
            dados = self.preparar_payload(dados, registro)
            if registro:
                return self.api.atualizar(self.recurso, registro["id"], dados)
            return self.api.criar(self.recurso, dados)

        self.dialogo_acao(titulo, self.campos, funcao,
                          f"{self.nome_singular.capitalize()} {'atualizado' if registro else 'cadastrado'} com sucesso.",
                          valores=registro)

    def excluir(self):
        registro = self.selecionado()
        if registro is None:
            return
        nome = rotulo_padrao(registro)
        if not messagebox.askyesno("Confirmar exclusão",
                                   f"Deseja realmente excluir {self.nome_singular} “{nome}”?\nEsta ação não pode ser desfeita.",
                                   icon="warning", parent=self.winfo_toplevel()):
            return
        self.executar_e_atualizar(lambda: self.api.excluir(self.recurso, registro["id"]),
                                  f"{self.nome_singular.capitalize()} excluído com sucesso.")

    # ----------------------------------------------------------- utilitários
    def executar_e_atualizar(self, funcao, mensagem, depois=None):
        def ok(resultado):
            self.app.sucesso(mensagem)
            self.atualizar()
            if depois:
                depois(resultado)

        self.executor.executar(funcao, ok)

    def dialogo_acao(self, titulo, campos, funcao, mensagem_sucesso, valores=None, subtitulo="",
                     texto_botao="Salvar"):
        """Abre formulário modal (carregando opções de campos 'relacao') e executa `funcao(dados)`."""
        relacionais = [c for c in campos if c.tipo == "relacao"]

        def carregar():
            return {c.chave: self.api.listar(c.recurso, **(c.filtro_opcoes or {})) for c in relacionais}

        def abrir(brutas):
            opcoes = {}
            for c in relacionais:
                rotulo = c.rotulo_opcao or rotulo_padrao
                opcoes[c.chave] = [(r["id"], rotulo(r)) for r in brutas.get(c.chave, [])]

            def ao_salvar(dados, dialogo):
                dialogo.definir_ocupado(True)

                def ok(_resultado):
                    dialogo.destroy()
                    self.app.sucesso(mensagem_sucesso)
                    self.atualizar()

                def erro(exc):
                    dialogo.definir_ocupado(False)
                    self.app.mostrar_erro(exc, pai=dialogo)

                self.executor.executar(lambda: funcao(dados), ok, erro)

            DialogoFormulario(self.winfo_toplevel(), titulo, campos, opcoes, valores, ao_salvar,
                              texto_botao, subtitulo)

        if relacionais:
            self.executor.executar(carregar, abrir)
        else:
            abrir({})
