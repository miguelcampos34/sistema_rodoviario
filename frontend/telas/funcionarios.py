from tkinter import ttk

from componentes.campos import Campo
from componentes.conversao import formatar_cpf, formatar_moeda, formatar_sim_nao, formatar_telefone
from componentes.tabela import Coluna

from .base import Filtro, TelaCRUD

_COMUNS = [
    Coluna("nome", "Nome", 200),
    Coluna("cpf", "CPF", 130, lambda v, r: formatar_cpf(v)),
    Coluna("telefone", "Telefone", 130, lambda v, r: formatar_telefone(v)),
]
_FIM = [
    Coluna("salario", "Salário", 110, lambda v, r: formatar_moeda(v), "e"),
    Coluna("ativo", "Ativo", 60, lambda v, r: formatar_sim_nao(v), "center"),
]
_CAMPOS_BASE = [
    Campo("nome", "Nome completo", "texto", True),
    Campo("cpf", "CPF", "cpf", True, ajuda="Não pode repetir entre funcionários."),
    Campo("telefone", "Telefone", "telefone", True),
]


class TelaMotoristas(TelaCRUD):
    recurso = "motoristas"
    nome_singular = "motorista"
    colunas = _COMUNS + [Coluna("cnh", "CNH", 110), Coluna("categoria_cnh", "Cat.", 60, ancora="center")] + _FIM
    campos = _CAMPOS_BASE + [
        Campo("cnh", "CNH", "texto", True, ajuda="11 dígitos."),
        Campo("categoria_cnh", "Categoria da CNH", "escolha", True,
              opcoes=[(c, c) for c in ("A", "B", "C", "D", "E", "AB", "AC", "AD", "AE")], padrao="D",
              ajuda="Para dirigir ônibus é exigida categoria D ou E."),
        Campo("salario", "Salário (R$)", "decimal", True, minimo=0),
        Campo("ativo", "Ativo", "bool", padrao=True),
    ]


class TelaAtendentes(TelaCRUD):
    recurso = "atendentes"
    nome_singular = "atendente"
    colunas = _COMUNS + _FIM
    campos = _CAMPOS_BASE + [
        Campo("salario", "Salário (R$)", "decimal", True, minimo=0),
        Campo("ativo", "Ativo", "bool", padrao=True),
    ]


class TelaTodosFuncionarios(TelaCRUD):
    recurso = "funcionarios"
    nome_singular = "funcionário"
    pode_criar = pode_editar = pode_excluir = False
    colunas = _COMUNS + [Coluna("categoria_display", "Categoria", 110), Coluna("cargo", "Cargo", 120)] + _FIM
    filtros = [Filtro("categoria", "Categoria", [("", "Todas"), ("MOTORISTA", "Motoristas"), ("ATENDENTE", "Atendentes")])]


class TelaFuncionarios(ttk.Frame):
    titulo = "Funcionários"
    subtitulo = "Motoristas e atendentes da companhia."

    def __init__(self, master, app):
        super().__init__(master)
        self.abas = ttk.Notebook(self)
        self.abas.pack(fill="both", expand=True)
        self._telas = []
        for classe, nome in ((TelaMotoristas, "  Motoristas  "), (TelaAtendentes, "  Atendentes  "),
                             (TelaTodosFuncionarios, "  Visão geral  ")):
            tela = classe(self.abas, app)
            self.abas.add(tela, text=nome)
            self._telas.append(tela)
        self.abas.bind("<<NotebookTabChanged>>", self._ao_trocar_aba)

    def _ao_trocar_aba(self, _evento):
        self._telas[self.abas.index(self.abas.select())].atualizar()
