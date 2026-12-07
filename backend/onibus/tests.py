from rest_framework.test import APITestCase

from common import fabricas


class OnibusAPITests(APITestCase):
    def payload(self, **kw):
        d = {"numero": "B-1", "tipo": "INTERESTADUAL", "capacidade": 40, "preco_passagem": "150.00"}
        d.update(kw)
        return d

    def test_crud_e_disponibilidade(self):
        r = self.client.post("/api/onibus/", self.payload(assentos_ocupados=10), format="json")
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.data["assentos_disponiveis"], 30)
        pk = r.data["id"]
        self.assertEqual(self.client.patch(f"/api/onibus/{pk}/", {"capacidade": 50}, format="json").data["assentos_disponiveis"], 40)
        self.assertEqual(self.client.delete(f"/api/onibus/{pk}/").status_code, 204)

    def test_validacoes(self):
        self.assertEqual(self.client.post("/api/onibus/", self.payload(assentos_ocupados=41), format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/onibus/", self.payload(preco_passagem="-1"), format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/onibus/", self.payload(capacidade=0), format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/onibus/", self.payload(), format="json").status_code, 201)
        self.assertEqual(self.client.post("/api/onibus/", self.payload(), format="json").status_code, 400)  # número duplicado

    def test_rodoviario_expoe_preco_fixo(self):
        r = self.client.post("/api/onibus/", self.payload(tipo="RODOVIARIO"), format="json")
        self.assertEqual(r.data["preco_fixo"], "150.00")
