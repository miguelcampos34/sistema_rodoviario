import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

from componentes.campos import Campo
from componentes.conversao import formatar_duracao, formatar_moeda, formatar_sim_nao, iso_para_br
from componentes.formulario import ErroFormulario, PainelFormulario
from componentes.tabela import Coluna
from interface.tema import CORES, cartao, fonte

from .base import Filtro, TelaCRUD


class TelaRotas(TelaCRUD):
    recurso = "rotas"
    nome_singular = "rota"
    colunas = [
        Coluna("origem", "Origem", 180),
        Coluna("destino", "Destino", 180),
        Coluna("distancia_km", "Distância", 100, lambda v, r: f"{v} km", "e"),
        Coluna("duracao_minutos", "Duração", 90, lambda v, r: formatar_duracao(v), "center"),
        Coluna("ativa", "Ativa", 60, lambda v, r: formatar_sim_nao(v), "center"),
    ]
    campos = [
        Campo("origem", "Origem", "texto", True),
        Campo("destino", "Destino", "texto", True),
        Campo("distancia_km", "Distância (km)", "decimal", True, minimo=0),
        Campo("duracao_minutos", "Duração estimada (minutos)", "inteiro", True, minimo=1),
        Campo("ativa", "Rota ativa", "bool", padrao=True),
    ]


class TelaMovimentos(TelaCRUD):
    recurso = "movimentos"
    nome_singular = "movimento"
    pode_criar = pode_editar = pode_excluir = False
    colunas = [
        Coluna("criado_em", "Data", 130, lambda v, r: iso_para_br(v)),
        Coluna("tipo_display", "Tipo", 160),
        Coluna("descricao", "Descrição", 300),
        Coluna("valor", "Valor", 120,
               lambda v, r: ("+ " if r.get("sentido") == "ENTRADA" else "− ") + formatar_moeda(v), "e"),
        Coluna("saldo_apos", "Saldo após", 120, lambda v, r: formatar_moeda(v), "e"),
    ]
    filtros = [Filtro("tipo", "Tipo", [
        ("", "Todos"), ("RECEITA_PASSAGEM", "Receita de passagem"), ("ESTORNO_PASSAGEM", "Estorno"),
        ("FOLHA", "Folha"), ("AJUSTE_CREDITO", "Ajuste (crédito)"), ("AJUSTE_DEBITO", "Ajuste (débito)")])]


class PainelDadosCompanhia(ttk.Frame):
    campos = [
        Campo("nome", "Nome da companhia", "texto", True),
        Campo("quantidade_funcionarios", "Quantidade de funcionários (quadro)", "inteiro", True, minimo=0, padrao=0),
        Campo("verba", "Verba disponível (R$)", "decimal", True, minimo=0, padrao="0",
              ajuda="Alterações geram um lançamento de ajuste no livro financeiro."),
        Campo("salario_base", "Salário base (R$)", "decimal", True, minimo=0, padrao="0"),
        Campo("politica_salarial", "Política salarial", "longo"),
    ]

    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.registro = None
        card = cartao(self)
        card.pack(fill="both", expand=True)
        corpo = tk.Frame(card, bg=CORES["cartao"], padx=28, pady=22)
        corpo.pack(fill="both", expand=True)
        tk.Label(corpo, text="Dados da companhia", font=fonte(14, True), bg=CORES["cartao"], anchor="w").pack(fill="x")
        self.lbl_resumo = tk.Label(corpo, text="", font=fonte(9), fg=CORES["muted"], bg=CORES["cartao"], anchor="w")
        self.lbl_resumo.pack(fill="x", pady=(0, 10))
        self.painel = PainelFormulario(corpo, self.campos)
        self.painel.pack(fill="x")
        botoes = tk.Frame(corpo, bg=CORES["cartao"])
        botoes.pack(fill="x", pady=(8, 0))
        ttk.Button(botoes, text="Salvar dados", style="Sucesso.TButton", command=self.salvar).pack(side="left")
        ttk.Button(botoes, text="Pagar folha do mês", style="Primario.TButton", command=self.pagar_folha).pack(side="left", padx=8)
        ttk.Button(botoes, text="Recarregar", style="Secundario.TButton", command=self.carregar).pack(side="left")
        self.carregar()

    def carregar(self):
        self.app.executor.executar(lambda: self.app.api.listar("companhias"), self._preencher)

    def _preencher(self, lista):
        self.registro = lista[0] if lista else None
        if self.registro:
            self.painel.definir_valores(self.registro)
            self.lbl_resumo.configure(text=(
                f"Funcionários cadastrados: {self.registro['funcionarios_cadastrados']}   •   "
                f"Folha mensal: {formatar_moeda(self.registro['folha_mensal'])}   •   "
                f"Verba atual: {formatar_moeda(self.registro['verba'])}"))
        else:
            self.lbl_resumo.configure(text="Nenhuma companhia cadastrada. Preencha os dados e salve para começar.")

    def salvar(self):
        try:
            dados = self.painel.coletar()
        except ErroFormulario as exc:
            messagebox.showwarning("Verifique os campos", str(exc), parent=self.winfo_toplevel())
            return
        api = self.app.api

        def tarefa():
            if self.registro:
                return api.atualizar("companhias", self.registro["id"], dados)
            return api.criar("companhias", dados)

        def ok(_r):
            self.app.sucesso("Dados da companhia salvos com sucesso.")
            self.carregar()

        self.app.executor.executar(tarefa, ok)

    def pagar_folha(self):
        if not self.registro:
            messagebox.showinfo("Companhia não cadastrada", "Salve os dados da companhia primeiro.",
                                parent=self.winfo_toplevel())
            return
        comp = simpledialog.askstring("Pagar folha", "Competência (AAAA-MM):",
                                      initialvalue=datetime.now().strftime("%Y-%m"), parent=self.winfo_toplevel())
        if not comp:
            return
        if not messagebox.askyesno("Confirmar pagamento",
                                   f"Debitar da verba a folha de {comp} "
                                   f"({formatar_moeda(self.registro['folha_mensal'])})?",
                                   parent=self.winfo_toplevel()):
            return

        def ok(_r):
            self.app.sucesso(f"Folha {comp} paga.")
            self.carregar()

        self.app.executor.executar(
            lambda: self.app.api.acao("companhias", self.registro["id"], "folha", {"competencia": comp.strip()}), ok)


class TelaCompanhia(ttk.Frame):
    titulo = "Companhia"
    subtitulo = "Dados, política salarial, rotas e movimentações financeiras."

    def __init__(self, master, app):
        super().__init__(master)
        self.abas = ttk.Notebook(self)
        self.abas.pack(fill="both", expand=True)
        self._abas = [PainelDadosCompanhia(self.abas, app), TelaRotas(self.abas, app), TelaMovimentos(self.abas, app)]
        for aba, nome in zip(self._abas, ("  Dados  ", "  Rotas  ", "  Financeiro  ")):
            self.abas.add(aba, text=nome)
        self.abas.bind("<<NotebookTabChanged>>", self._trocou)

    def _trocou(self, _e):
        aba = self._abas[self.abas.index(self.abas.select())]
        getattr(aba, "atualizar", getattr(aba, "carregar", lambda: None))()
