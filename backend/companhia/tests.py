from decimal import Decimal

from rest_framework.test import APITestCase

from common import fabricas
from companhia.models import MovimentoFinanceiro


class CompanhiaAPITests(APITestCase):
    def test_crud_e_verba_inicial_gera_movimento(self):
        r = self.client.post("/api/companhias/", {
            "nome": "Viação X", "quantidade_funcionarios": 5, "verba": "1000.00",
            "salario_base": "2000.00", "politica_salarial": "Padrão"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(Decimal(r.data["verba"]), Decimal("1000.00"))
        self.assertEqual(MovimentoFinanceiro.objects.count(), 1)
        pk = r.data["id"]
        r = self.client.patch(f"/api/companhias/{pk}/", {"verba": "800.00"}, format="json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(Decimal(r.data["verba"]), Decimal("800.00"))
        self.assertEqual(MovimentoFinanceiro.objects.count(), 2)

    def test_valores_negativos_rejeitados(self):
        r = self.client.post("/api/companhias/", {"nome": "Y", "verba": "-1", "salario_base": "10"}, format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/companhias/", {"nome": "Y", "verba": "1", "salario_base": "-10"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_rota_exige_companhia_e_origem_diferente_destino(self):
        dados = {"origem": "A", "destino": "B", "distancia_km": "10", "duracao_minutos": 30}
        self.assertEqual(self.client.post("/api/rotas/", dados, format="json").status_code, 400)
        fabricas.criar_companhia()
        self.assertEqual(self.client.post("/api/rotas/", dados, format="json").status_code, 201)
        self.assertEqual(self.client.post("/api/rotas/", dados, format="json").status_code, 400)  # duplicada
        igual = dict(dados, destino="a")
        self.assertEqual(self.client.post("/api/rotas/", igual, format="json").status_code, 400)

    def test_folha_debita_verba_e_nao_repete_competencia(self):
        c = fabricas.criar_companhia(verba=Decimal("10000.00"))
        fabricas.criar_motorista(salario=Decimal("4000.00"))
        fabricas.criar_atendente(salario=Decimal("2000.00"))
        r = self.client.post(f"/api/companhias/{c.pk}/folha/", {"competencia": "2026-12"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        c.refresh_from_db()
        self.assertEqual(c.verba, Decimal("4000.00"))
        r = self.client.post(f"/api/companhias/{c.pk}/folha/", {"competencia": "2026-12"}, format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post(f"/api/companhias/{c.pk}/folha/", {"competencia": "12/2026"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_folha_com_verba_insuficiente(self):
        c = fabricas.criar_companhia(verba=Decimal("100.00"))
        fabricas.criar_motorista(salario=Decimal("4000.00"))
        r = self.client.post(f"/api/companhias/{c.pk}/folha/", {"competencia": "2026-11"}, format="json")
        self.assertEqual(r.status_code, 400)
        c.refresh_from_db()
        self.assertEqual(c.verba, Decimal("100.00"))

    def test_dashboard_e_saude(self):
        self.assertEqual(self.client.get("/api/saude/").status_code, 200)
        r = self.client.get("/api/dashboard/")
        self.assertEqual(r.status_code, 200)
        for chave in ("funcionarios", "passageiros", "onibus", "viagens_total"):
            self.assertIn(chave, r.data)
