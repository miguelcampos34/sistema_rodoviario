from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from rest_framework.test import APITestCase

from common import fabricas
from onibus.models import Onibus
from viagens.models import Passagem, Viagem


class ViagensAPITests(APITestCase):
    def setUp(self):
        self.companhia = fabricas.criar_companhia(verba=Decimal("1000.00"))

    def payload(self, **kw):
        d = {
            "tipo": "INTERESTADUAL", "origem": "Brasília - DF", "destino": "Goiânia - GO",
            "distancia_km": "209.0", "duracao_minutos": 210,
            "motorista": fabricas.criar_motorista().pk, "onibus": fabricas.criar_onibus().pk,
            "partida": (timezone.now() + timedelta(days=1)).isoformat(),
        }
        d.update(kw)
        return d

    def vender(self, viagem, passageiro, assento=None):
        corpo = {"passageiro": passageiro.pk}
        if assento:
            corpo["assento"] = assento
        return self.client.post(f"/api/viagens/{viagem.pk}/vender-passagem/", corpo, format="json")

    # ---------------------------------------------------------------- CRUD
    def test_crud_viagem(self):
        r = self.client.post("/api/viagens/", self.payload(), format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.data["status"], "AGENDADA")
        self.assertEqual(r.data["preco_passagem"], "100.00")  # herda do ônibus
        self.assertIsNotNone(r.data["chegada"])
        pk = r.data["id"]
        self.assertEqual(self.client.patch(f"/api/viagens/{pk}/", {"preco_passagem": "120.00"}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/viagens/{pk}/").status_code, 204)

    def test_campos_obrigatorios(self):
        r = self.client.post("/api/viagens/", {"tipo": "INTERESTADUAL"}, format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/viagens/", self.payload(distancia_km=None), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("distancia_km", r.data)

    def test_viagem_rodoviaria_usa_preco_fixo_do_onibus(self):
        bus = fabricas.criar_onibus(tipo=Onibus.Tipo.RODOVIARIO, preco_passagem=Decimal("45.00"))
        r = self.client.post("/api/viagens/", self.payload(tipo="RODOVIARIA", onibus=bus.pk, preco_passagem="999"), format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.data["preco_passagem"], "45.00")

    def test_tipo_de_onibus_incompativel(self):
        bus = fabricas.criar_onibus(tipo=Onibus.Tipo.RODOVIARIO)
        r = self.client.post("/api/viagens/", self.payload(onibus=bus.pk), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("onibus", r.data)

    # ------------------------------------------------------------ motorista
    def test_motorista_nao_pode_ter_viagens_simultaneas(self):
        motorista = fabricas.criar_motorista()
        partida = timezone.now() + timedelta(days=3)
        r1 = self.client.post("/api/viagens/", self.payload(motorista=motorista.pk, partida=partida.isoformat()), format="json")
        self.assertEqual(r1.status_code, 201, r1.content)
        sobreposta = partida + timedelta(hours=1)
        r2 = self.client.post("/api/viagens/", self.payload(motorista=motorista.pk, partida=sobreposta.isoformat()), format="json")
        self.assertEqual(r2.status_code, 400)
        self.assertIn("motorista", r2.data)
        depois = partida + timedelta(minutes=211)
        r3 = self.client.post("/api/viagens/", self.payload(motorista=motorista.pk, partida=depois.isoformat()), format="json")
        self.assertEqual(r3.status_code, 201, r3.content)

    def test_cnh_sem_categoria_para_onibus(self):
        motorista = fabricas.criar_motorista(categoria_cnh="B")
        r = self.client.post("/api/viagens/", self.payload(motorista=motorista.pk), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("motorista", r.data)

    # ---------------------------------------------------------- passagens
    def test_venda_paga_credita_verba_e_atualiza_assentos(self):
        viagem = fabricas.criar_viagem()
        passageiro = fabricas.criar_passageiro(idade=30)
        r = self.vender(viagem, passageiro)
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.data["valor_pago"], "100.00")
        self.assertEqual(r.data["assento"], 1)
        self.companhia.refresh_from_db()
        self.assertEqual(self.companhia.verba, Decimal("1100.00"))
        viagem.onibus.refresh_from_db()
        self.assertEqual(viagem.onibus.assentos_ocupados, 1)
        info = self.client.get(f"/api/viagens/{viagem.pk}/").data
        self.assertEqual(info["assentos_ocupados"], 1)
        self.assertEqual(info["assentos_disponiveis"], 3)

    def test_gratuidades(self):
        viagem = fabricas.criar_viagem(onibus=fabricas.criar_onibus(capacidade=10))
        casos = [fabricas.criar_passageiro(idade=70), fabricas.criar_passageiro(idade=5),
                 fabricas.criar_passageiro(idade=40, pcd=True)]
        for p in casos:
            r = self.vender(viagem, p)
            self.assertEqual(r.status_code, 201, r.content)
            self.assertEqual(r.data["valor_pago"], "0.00")
            self.assertTrue(r.data["gratuita"])
        self.companhia.refresh_from_db()
        self.assertEqual(self.companhia.verba, Decimal("1000.00"))  # nenhuma receita

    def test_nao_ultrapassa_capacidade(self):
        viagem = fabricas.criar_viagem(onibus=fabricas.criar_onibus(capacidade=2))
        self.assertEqual(self.vender(viagem, fabricas.criar_passageiro()).status_code, 201)
        self.assertEqual(self.vender(viagem, fabricas.criar_passageiro()).status_code, 201)
        r = self.vender(viagem, fabricas.criar_passageiro())
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Passagem.objects.filter(viagem=viagem).count(), 2)

    def test_assento_ocupado_e_passageiro_repetido(self):
        viagem = fabricas.criar_viagem()
        p1, p2 = fabricas.criar_passageiro(), fabricas.criar_passageiro()
        self.assertEqual(self.vender(viagem, p1, assento=3).status_code, 201)
        self.assertEqual(self.vender(viagem, p2, assento=3).status_code, 400)
        self.assertEqual(self.vender(viagem, p1).status_code, 400)
        self.assertEqual(self.vender(viagem, p2, assento=99).status_code, 400)

    def test_cancelar_passagem_estorna(self):
        viagem = fabricas.criar_viagem()
        r = self.vender(viagem, fabricas.criar_passageiro())
        r2 = self.client.post(f"/api/passagens/{r.data['id']}/cancelar/")
        self.assertEqual(r2.status_code, 200, r2.content)
        self.assertEqual(r2.data["status"], "CANCELADA")
        self.companhia.refresh_from_db()
        self.assertEqual(self.companhia.verba, Decimal("1000.00"))
        self.assertEqual(self.client.post(f"/api/passagens/{r.data['id']}/cancelar/").status_code, 409)
        viagem.onibus.refresh_from_db()
        self.assertEqual(viagem.onibus.assentos_ocupados, 0)

    def test_historico_do_passageiro(self):
        viagem = fabricas.criar_viagem()
        passageiro = fabricas.criar_passageiro()
        self.vender(viagem, passageiro)
        r = self.client.get(f"/api/passageiros/{passageiro.pk}/historico/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)

    def test_criar_passagem_via_endpoint_de_passagens(self):
        viagem = fabricas.criar_viagem()
        passageiro = fabricas.criar_passageiro()
        r = self.client.post("/api/passagens/", {"viagem": viagem.pk, "passageiro": passageiro.pk}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(self.client.post("/api/passagens/", {"passageiro": passageiro.pk}, format="json").status_code, 400)

    # ------------------------------------------------------------- estados
    def test_ciclo_de_vida_e_operacoes_incompativeis(self):
        viagem = fabricas.criar_viagem()
        passageiro = fabricas.criar_passageiro()
        self.assertEqual(self.client.post(f"/api/viagens/{viagem.pk}/concluir/").status_code, 409)
        self.assertEqual(self.client.post(f"/api/viagens/{viagem.pk}/iniciar/").status_code, 200)
        self.assertEqual(self.vender(viagem, passageiro).status_code, 409)  # já em andamento
        self.assertEqual(self.client.patch(f"/api/viagens/{viagem.pk}/", {"origem": "X"}, format="json").status_code, 409)
        self.assertEqual(self.client.post(f"/api/viagens/{viagem.pk}/cancelar/").status_code, 409)
        self.assertEqual(self.client.delete(f"/api/viagens/{viagem.pk}/").status_code, 409)
        self.assertEqual(self.client.post(f"/api/viagens/{viagem.pk}/concluir/").status_code, 200)
        self.assertEqual(self.client.post(f"/api/viagens/{viagem.pk}/iniciar/").status_code, 409)

    def test_cancelar_viagem_estorna_todas_as_passagens(self):
        viagem = fabricas.criar_viagem()
        self.vender(viagem, fabricas.criar_passageiro())
        self.vender(viagem, fabricas.criar_passageiro(idade=70))
        r = self.client.post(f"/api/viagens/{viagem.pk}/cancelar/")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.data["status"], "CANCELADA")
        self.assertEqual(Passagem.objects.filter(viagem=viagem, status="ATIVA").count(), 0)
        self.companhia.refresh_from_db()
        self.assertEqual(self.companhia.verba, Decimal("1000.00"))

    def test_nao_reduz_capacidade_abaixo_das_vendas(self):
        bus = fabricas.criar_onibus(capacidade=4)
        viagem = fabricas.criar_viagem(onibus=bus)
        for _ in range(3):
            self.vender(viagem, fabricas.criar_passageiro())
        r = self.client.patch(f"/api/onibus/{bus.pk}/", {"capacidade": 2}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_excluir_motorista_com_viagem_e_bloqueado(self):
        viagem = fabricas.criar_viagem()
        r = self.client.delete(f"/api/motoristas/{viagem.motorista.pk}/")
        self.assertEqual(r.status_code, 409)

    def test_token_opcional(self):
        import os
        os.environ["API_TOKEN"] = "segredo"
        try:
            self.assertEqual(self.client.get("/api/passageiros/").status_code, 403)
            self.assertEqual(self.client.get("/api/passageiros/", HTTP_X_API_TOKEN="segredo").status_code, 200)
            self.assertEqual(self.client.get("/api/saude/").status_code, 200)
        finally:
            del os.environ["API_TOKEN"]
