from componentes.campos import Campo
from componentes.conversao import formatar_cpf, formatar_moeda, formatar_sim_nao, formatar_telefone, iso_para_br
from componentes.dialogo_tabela import DialogoTabela
from componentes.tabela import Coluna

from .base import Acao, Filtro, TelaCRUD


class TelaPassageiros(TelaCRUD):
    titulo = "Passageiros"
    subtitulo = "Cadastro de passageiros, gratuidades e histórico de passagens."
    recurso = "passageiros"
    nome_singular = "passageiro"
    colunas = [
        Coluna("nome", "Nome", 220),
        Coluna("cpf", "CPF", 130, lambda v, r: formatar_cpf(v)),
        Coluna("telefone", "Telefone", 130, lambda v, r: formatar_telefone(v)),
        Coluna("idade", "Idade", 60, ancora="center"),
        Coluna("pcd", "PCD", 60, lambda v, r: formatar_sim_nao(v), "center"),
        Coluna("motivo_gratuidade", "Gratuidade", 220, lambda v, r: v or "Paga passagem"),
    ]
    campos = [
        Campo("nome", "Nome completo", "texto", True),
        Campo("cpf", "CPF", "cpf", True, ajuda="Somente números ou com máscara; não pode repetir."),
        Campo("telefone", "Telefone", "telefone", True, ajuda="DDD + número."),
        Campo("idade", "Idade", "inteiro", True, minimo=0),
        Campo("pcd", "Pessoa com deficiência (PCD)", "bool", padrao=False),
    ]
    filtros = [Filtro("pcd", "PCD", [("", "Todos"), ("true", "Somente PCD")])]
    acoes = [
        Acao("🎫 Comprar passagem", "comprar_passagem", "Primario.TButton"),
        Acao("🕘 Histórico", "mostrar_historico"),
    ]

    def mostrar_historico(self, registro):
        def abrir(passagens):
            colunas = [
                Coluna("viagem_descricao", "Viagem", 260),
                Coluna("assento", "Assento", 70, ancora="center"),
                Coluna("valor_pago", "Valor pago", 100, lambda v, r: formatar_moeda(v)),
                Coluna("motivo_gratuidade", "Gratuidade", 170, lambda v, r: v or "—"),
                Coluna("status_display", "Status", 90),
                Coluna("criado_em", "Comprada em", 130, lambda v, r: iso_para_br(v)),
            ]
            DialogoTabela(self.winfo_toplevel(), f"Histórico de {registro['nome']}", colunas, passagens,
                          f"{len(passagens)} passagem(ns) registrada(s)")

        self.executor.executar(lambda: self.api.acao("passageiros", registro["id"], "historico", metodo="GET"), abrir)

    def comprar_passagem(self, registro):
        campos = [
            Campo("viagem", "Viagem", "relacao", True, recurso="viagens", filtro_opcoes={"status": "AGENDADA"},
                  rotulo_opcao=lambda r: (f"{r['origem']} → {r['destino']} • {iso_para_br(r['partida'])} • "
                                          f"{formatar_moeda(r['preco_passagem'])} • {r['assentos_disponiveis']} livres")),
            Campo("assento", "Assento (opcional)", "inteiro", minimo=1, ajuda="Vazio = primeiro assento livre."),
        ]
        self.dialogo_acao(
            f"Comprar passagem — {registro['nome']}", campos,
            lambda d: self.api.criar("passagens", {"passageiro": registro["id"], **{k: v for k, v in d.items() if v is not None}}),
            "Passagem registrada com sucesso.",
            subtitulo=("Passageiro isento: " + registro["motivo_gratuidade"]) if registro.get("gratuito") else "",
            texto_botao="Comprar",
        )
