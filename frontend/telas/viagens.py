from tkinter import messagebox

from componentes.campos import Campo
from componentes.conversao import formatar_cpf, formatar_moeda, iso_para_br
from componentes.dialogo_tabela import DialogoTabela
from componentes.tabela import Coluna

from .base import Acao, Filtro, TelaCRUD


class TelaViagens(TelaCRUD):
    titulo = "Viagens"
    subtitulo = "Viagens interestaduais e rodoviárias, motoristas, ônibus e passageiros."
    recurso = "viagens"
    nome_singular = "viagem"
    texto_novo = "＋ Nova viagem"
    colunas = [
        Coluna("tipo_display", "Tipo", 100),
        Coluna("origem", "Origem", 130),
        Coluna("destino", "Destino", 130),
        Coluna("partida", "Partida", 125, lambda v, r: iso_para_br(v)),
        Coluna("chegada", "Chegada prevista", 125, lambda v, r: iso_para_br(v)),
        Coluna("motorista_nome", "Motorista", 140),
        Coluna("onibus_numero", "Ônibus", 80),
        Coluna("preco_passagem", "Preço", 90, lambda v, r: formatar_moeda(v), "e"),
        Coluna("assentos_ocupados", "Ocupação", 80, lambda v, r: f"{v}/{r.get('capacidade')}", "center"),
        Coluna("status_display", "Status", 100),
    ]
    campos = [
        Campo("tipo", "Tipo de viagem", "escolha", True,
              opcoes=[("INTERESTADUAL", "Interestadual"), ("RODOVIARIA", "Rodoviária (preço fixo)")],
              padrao="INTERESTADUAL"),
        Campo("rota", "Rota (opcional)", "relacao", recurso="rotas", filtro_opcoes={"ativa": "true"},
              rotulo_opcao=lambda r: f"{r['origem']} → {r['destino']}",
              ajuda="Preenche origem, destino, distância e duração quando em branco."),
        Campo("origem", "Origem", "texto"),
        Campo("destino", "Destino", "texto"),
        Campo("distancia_km", "Distância (km)", "decimal", minimo=0),
        Campo("duracao_minutos", "Duração estimada (minutos)", "inteiro", minimo=1),
        Campo("motorista", "Motorista", "relacao", True, recurso="motoristas", filtro_opcoes={"ativo": "true"},
              rotulo_opcao=lambda r: f"{r['nome']} (CNH {r['categoria_cnh']})"),
        Campo("onibus", "Ônibus", "relacao", True, recurso="onibus", filtro_opcoes={"ativo": "true"},
              rotulo_opcao=lambda r: f"{r['numero']} • {r['tipo_display']} • {r['capacidade']} lugares"),
        Campo("preco_passagem", "Preço da passagem (R$)", "decimal", minimo=0,
              ajuda="Vazio = preço do ônibus. Viagens rodoviárias usam sempre o preço fixo do ônibus."),
        Campo("partida", "Partida", "datahora", True, ajuda="Formato: dd/mm/aaaa HH:MM"),
    ]
    filtros = [
        Filtro("status", "Status", [("", "Todos"), ("AGENDADA", "Agendada"), ("EM_ANDAMENTO", "Em andamento"),
                                    ("CONCLUIDA", "Concluída"), ("CANCELADA", "Cancelada")]),
        Filtro("tipo", "Tipo", [("", "Todos"), ("INTERESTADUAL", "Interestadual"), ("RODOVIARIA", "Rodoviária")]),
    ]
    acoes = [
        Acao("🎫 Vender passagem", "vender_passagem", "Primario.TButton"),
        Acao("👥 Passageiros", "ver_passageiros"),
        Acao("▶ Iniciar", "iniciar"),
        Acao("■ Concluir", "concluir"),
        Acao("⊘ Cancelar viagem", "cancelar_viagem"),
    ]

    def pode_editar_registro(self, registro):
        if registro.get("status") != "AGENDADA":
            return False, "Somente viagens agendadas podem ser editadas."
        return True, ""

    # ---------------------------------------------------------- ações
    def _transicao(self, registro, acao, titulo, mensagem, sucesso):
        if not messagebox.askyesno(titulo, mensagem, parent=self.winfo_toplevel()):
            return
        self.executar_e_atualizar(lambda: self.api.acao("viagens", registro["id"], acao), sucesso)

    def iniciar(self, registro):
        self._transicao(registro, "iniciar", "Iniciar viagem",
                        f"Iniciar a viagem {registro['origem']} → {registro['destino']}?\n"
                        "Após iniciada, não será possível vender passagens nem editar a viagem.",
                        "Viagem iniciada.")

    def concluir(self, registro):
        self._transicao(registro, "concluir", "Concluir viagem",
                        "Confirmar a conclusão desta viagem?", "Viagem concluída.")

    def cancelar_viagem(self, registro):
        self._transicao(registro, "cancelar", "Cancelar viagem",
                        "Cancelar esta viagem? Todas as passagens ativas serão canceladas e estornadas.",
                        "Viagem cancelada e passagens estornadas.")

    def vender_passagem(self, registro):
        campos = [
            Campo("passageiro", "Passageiro", "relacao", True, recurso="passageiros",
                  rotulo_opcao=lambda r: (f"{r['nome']} • {formatar_cpf(r['cpf'])}"
                                          + (" • isento" if r.get("gratuito") else ""))),
            Campo("assento", "Assento (opcional)", "inteiro", minimo=1, ajuda="Vazio = primeiro assento livre."),
        ]
        self.dialogo_acao(
            "Vender passagem", campos,
            lambda d: self.api.acao("viagens", registro["id"], "vender-passagem",
                                    {k: v for k, v in d.items() if v is not None}),
            "Passagem vendida com sucesso.",
            subtitulo=(f"{registro['origem']} → {registro['destino']} • {iso_para_br(registro['partida'])} • "
                       f"{registro['assentos_disponiveis']} assento(s) livre(s) • "
                       f"{formatar_moeda(registro['preco_passagem'])}"),
            texto_botao="Vender",
        )

    def ver_passageiros(self, registro):
        def abrir(passagens):
            colunas = [
                Coluna("assento", "Assento", 70, ancora="center"),
                Coluna("passageiro_nome", "Passageiro", 220),
                Coluna("valor_pago", "Valor pago", 100, lambda v, r: formatar_moeda(v), "e"),
                Coluna("motivo_gratuidade", "Gratuidade", 180, lambda v, r: v or "—"),
                Coluna("status_display", "Status", 90),
            ]
            DialogoTabela(self.winfo_toplevel(), "Passageiros da viagem", colunas, passagens,
                          f"{registro['origem']} → {registro['destino']} • {iso_para_br(registro['partida'])}")

        self.executor.executar(lambda: self.api.acao("viagens", registro["id"], "passagens", metodo="GET"), abrir)
