from tkinter import messagebox

from componentes.campos import Campo
from componentes.conversao import formatar_cpf, formatar_moeda, iso_para_br
from componentes.tabela import Coluna

from .base import Acao, Filtro, TelaCRUD


class TelaPassagens(TelaCRUD):
    titulo = "Passagens"
    subtitulo = "Venda, consulta e cancelamento de passagens."
    recurso = "passagens"
    nome_singular = "passagem"
    pode_editar = False
    pode_excluir = False
    texto_novo = "＋ Vender passagem"
    colunas = [
        Coluna("id", "Nº", 60, ancora="center"),
        Coluna("passageiro_nome", "Passageiro", 190),
        Coluna("viagem_descricao", "Viagem", 280),
        Coluna("assento", "Assento", 70, ancora="center"),
        Coluna("preco_base", "Preço base", 100, lambda v, r: formatar_moeda(v), "e"),
        Coluna("valor_pago", "Valor pago", 100, lambda v, r: formatar_moeda(v), "e"),
        Coluna("motivo_gratuidade", "Gratuidade", 170, lambda v, r: v or "—"),
        Coluna("status_display", "Status", 90),
        Coluna("criado_em", "Emitida em", 125, lambda v, r: iso_para_br(v)),
    ]
    filtros = [Filtro("status", "Status", [("", "Todas"), ("ATIVA", "Ativas"), ("CANCELADA", "Canceladas")])]
    acoes = [Acao("⊘ Cancelar passagem", "cancelar", "Perigo.TButton")]
    campos = [
        Campo("viagem", "Viagem", "relacao", True, recurso="viagens", filtro_opcoes={"status": "AGENDADA"},
              rotulo_opcao=lambda r: (f"{r['origem']} → {r['destino']} • {iso_para_br(r['partida'])} • "
                                      f"{r['assentos_disponiveis']} livres")),
        Campo("passageiro", "Passageiro", "relacao", True, recurso="passageiros",
              rotulo_opcao=lambda r: (f"{r['nome']} • {formatar_cpf(r['cpf'])}"
                                      + (" • isento" if r.get("gratuito") else ""))),
        Campo("assento", "Assento (opcional)", "inteiro", minimo=1, ajuda="Vazio = primeiro assento livre."),
    ]

    def novo(self):
        self.dialogo_acao(
            "Vender passagem", self.campos,
            lambda d: self.api.criar("passagens", {k: v for k, v in d.items() if v is not None}),
            "Passagem vendida com sucesso.",
            subtitulo="O valor é calculado automaticamente, aplicando as regras de gratuidade.",
            texto_botao="Vender",
        )

    def cancelar(self, registro):
        if registro.get("status") != "ATIVA":
            messagebox.showinfo("Passagem já cancelada", "Esta passagem já está cancelada.",
                                parent=self.winfo_toplevel())
            return
        if messagebox.askyesno("Cancelar passagem",
                               f"Cancelar a passagem nº {registro['id']} de {registro['passageiro_nome']}?\n"
                               "O valor pago será estornado.", parent=self.winfo_toplevel()):
            self.executar_e_atualizar(lambda: self.api.acao("passagens", registro["id"], "cancelar"),
                                      "Passagem cancelada e valor estornado.")
