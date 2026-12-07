import tkinter as tk
from tkinter import ttk

from componentes.cartao import CartaoIndicador
from componentes.conversao import formatar_moeda, iso_para_br
from componentes.tabela import Coluna, TabelaDados
from interface.tema import CORES, cartao, fonte


class TelaDashboard(ttk.Frame):
    titulo = "Dashboard"
    subtitulo = "Visão geral da operação da companhia."

    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        self.columnconfigure((0, 1, 2, 3), weight=1, uniform="k")
        specs = [("funcionarios", "Funcionários", CORES["primaria"]), ("passageiros", "Passageiros", CORES["sucesso"]),
                 ("onibus", "Ônibus", CORES["alerta"]), ("viagens", "Viagens", CORES["info"])]
        self.kpis = {}
        for i, (chave, titulo, cor) in enumerate(specs):
            c = CartaoIndicador(self, titulo, cor)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0), pady=(0, 8))
            self.kpis[chave] = c
        specs2 = [("verba", "Verba disponível", CORES["sucesso"]), ("receita", "Receita de passagens", CORES["primaria"]),
                  ("folha", "Folha mensal", CORES["alerta"]), ("companhia", "Companhia", CORES["muted"])]
        for i, (chave, titulo, cor) in enumerate(specs2):
            c = CartaoIndicador(self, titulo, cor)
            c.grid(row=1, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0), pady=(0, 12))
            self.kpis[chave] = c
        caixa = cartao(self)
        caixa.grid(row=2, column=0, columnspan=4, sticky="nsew")
        self.rowconfigure(2, weight=1)
        topo = tk.Frame(caixa, bg=CORES["cartao"])
        topo.pack(fill="x", padx=16, pady=(12, 4))
        tk.Label(topo, text="Próximas viagens", font=fonte(12, True), bg=CORES["cartao"]).pack(side="left")
        ttk.Button(topo, text="⟳ Atualizar", style="Secundario.TButton", command=self.atualizar).pack(side="right")
        self.tabela = TabelaDados(caixa, [
            Coluna("origem", "Origem", 160), Coluna("destino", "Destino", 160),
            Coluna("partida", "Partida", 140, lambda v, r: iso_para_br(v)),
            Coluna("motorista", "Motorista", 170), Coluna("onibus", "Ônibus", 90),
            Coluna("assentos_disponiveis", "Assentos livres", 110, ancora="center"),
        ], altura=7)
        self.tabela.pack(fill="both", expand=True, padx=1, pady=(0, 1))
        self.atualizar()

    def atualizar(self):
        self.app.executor.executar(lambda: self.app.api.obter_simples("dashboard"), self._preencher)

    def _preencher(self, d):
        v = d["viagens"]
        self.kpis["funcionarios"].definir(d["funcionarios"], f"{d['motoristas']} motoristas • {d['atendentes']} atendentes")
        self.kpis["passageiros"].definir(d["passageiros"], "cadastrados")
        self.kpis["onibus"].definir(d["onibus"], f"{d['onibus_ativos']} ativos")
        self.kpis["viagens"].definir(d["viagens_total"], f"{v.get('AGENDADA', 0)} agendadas • {v.get('EM_ANDAMENTO', 0)} em andamento")
        self.kpis["verba"].definir(formatar_moeda(d["verba"]))
        self.kpis["receita"].definir(formatar_moeda(d["receita_passagens"]), "passagens ativas")
        self.kpis["folha"].definir(formatar_moeda(d["folha_mensal"]), "funcionários ativos")
        self.kpis["companhia"].definir(d["companhia"] or "—", "")
        self.kpis["companhia"].valor.configure(font=fonte(16, True))
        self.tabela.carregar(d["proximas_viagens"])
