from componentes.campos import Campo
from componentes.conversao import formatar_moeda, formatar_sim_nao
from componentes.tabela import Coluna

from .base import Filtro, TelaCRUD


class TelaOnibus(TelaCRUD):
    titulo = "Ônibus"
    subtitulo = "Frota, capacidade, ocupação e preço das passagens."
    recurso = "onibus"
    nome_singular = "ônibus"
    texto_novo = "＋ Novo ônibus"
    colunas = [
        Coluna("numero", "Identificação", 120),
        Coluna("tipo_display", "Tipo", 170),
        Coluna("capacidade", "Capacidade", 90, ancora="center"),
        Coluna("assentos_ocupados", "Ocupados", 80, ancora="center"),
        Coluna("assentos_disponiveis", "Disponíveis", 90, ancora="center"),
        Coluna("preco_passagem", "Preço da passagem", 130, lambda v, r: formatar_moeda(v), "e"),
        Coluna("ativo", "Ativo", 60, lambda v, r: formatar_sim_nao(v), "center"),
    ]
    campos = [
        Campo("numero", "Número de identificação", "texto", True),
        Campo("tipo", "Tipo", "escolha", True,
              opcoes=[("INTERESTADUAL", "Interestadual"), ("RODOVIARIO", "Rodoviário (preço fixo)")],
              padrao="INTERESTADUAL"),
        Campo("capacidade", "Capacidade máxima (assentos)", "inteiro", True, minimo=1),
        Campo("assentos_ocupados", "Assentos ocupados", "inteiro", padrao=0, minimo=0,
              ajuda="Atualizado automaticamente pelas vendas da viagem ativa."),
        Campo("preco_passagem", "Preço da passagem (R$)", "decimal", True, minimo=0),
        Campo("ativo", "Ativo", "bool", padrao=True),
    ]
    filtros = [
        Filtro("tipo", "Tipo", [("", "Todos"), ("INTERESTADUAL", "Interestadual"), ("RODOVIARIO", "Rodoviário")]),
    ]

    def preparar_payload(self, dados, registro):
        if dados.get("assentos_ocupados") is None:
            dados["assentos_ocupados"] = 0
        return dados
