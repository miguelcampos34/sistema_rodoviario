from rest_framework.test import APITestCase

from common import fabricas
from passageiros.models import Passageiro


class PassageirosAPITests(APITestCase):
    def payload(self, **kw):
        d = {"nome": "Maria", "cpf": fabricas.proximo_cpf(), "telefone": "61988887777", "idade": 30, "pcd": False}
        d.update(kw)
        return d

    def test_crud(self):
        r = self.client.post("/api/passageiros/", self.payload(), format="json")
        self.assertEqual(r.status_code, 201, r.content)
        pk = r.data["id"]
        self.assertFalse(r.data["gratuito"])
        self.assertEqual(self.client.patch(f"/api/passageiros/{pk}/", {"idade": 70}, format="json").data["gratuito"], True)
        self.assertEqual(self.client.delete(f"/api/passageiros/{pk}/").status_code, 204)

    def test_gratuidade_nas_fronteiras(self):
        casos = [(5, False, True), (6, False, False), (64, False, False), (65, False, True), (0, False, True), (30, True, True)]
        for idade, pcd, esperado in casos:
            r = self.client.post("/api/passageiros/", self.payload(idade=idade, pcd=pcd), format="json")
            self.assertEqual(r.status_code, 201, r.content)
            self.assertEqual(r.data["gratuito"], esperado, (idade, pcd))

    def test_cpf_duplicado_e_invalido(self):
        p = self.payload()
        self.assertEqual(self.client.post("/api/passageiros/", p, format="json").status_code, 201)
        r = self.client.post("/api/passageiros/", dict(p, nome="Outro"), format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.client.post("/api/passageiros/", self.payload(cpf="123"), format="json").status_code, 400)
        self.assertEqual(Passageiro.objects.count(), 1)

    def test_obrigatorios_e_idade_invalida(self):
        r = self.client.post("/api/passageiros/", {"nome": "X"}, format="json")
        self.assertEqual(r.status_code, 400)
        for campo in ("cpf", "telefone", "idade"):
            self.assertIn(campo, r.data)
        self.assertEqual(self.client.post("/api/passageiros/", self.payload(idade=-1), format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/passageiros/", self.payload(idade=200), format="json").status_code, 400)
