from rest_framework.test import APITestCase

from common import fabricas
from funcionarios.models import Atendente, Funcionario, Motorista


class FuncionariosAPITests(APITestCase):
    def payload_motorista(self, **kw):
        d = {"nome": "João", "cpf": fabricas.proximo_cpf(), "telefone": "(61) 99999-0000",
             "cnh": "12345678900", "categoria_cnh": "D", "salario": "4000.00"}
        d.update(kw)
        return d

    def test_crud_motorista(self):
        r = self.client.post("/api/motoristas/", self.payload_motorista(), format="json")
        self.assertEqual(r.status_code, 201, r.content)
        pk = r.data["id"]
        self.assertEqual(r.data["categoria"], "MOTORISTA")
        self.assertEqual(self.client.patch(f"/api/motoristas/{pk}/", {"salario": "4500.00"}, format="json").status_code, 200)
        self.assertEqual(self.client.get(f"/api/motoristas/{pk}/").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/motoristas/{pk}/").status_code, 204)
        self.assertEqual(Funcionario.objects.count(), 0)

    def test_crud_atendente_e_listagem_por_categoria(self):
        cpf = fabricas.proximo_cpf()
        r = self.client.post("/api/atendentes/", {"nome": "Ana", "cpf": cpf, "telefone": "6133334444", "salario": "2000"}, format="json")
        self.assertEqual(r.status_code, 201, r.content)
        fabricas.criar_motorista()
        self.assertEqual(len(self.client.get("/api/funcionarios/").data), 2)
        self.assertEqual(len(self.client.get("/api/funcionarios/?categoria=ATENDENTE").data), 1)
        self.assertEqual(len(self.client.get("/api/atendentes/").data), 1)
        self.assertEqual(Atendente.objects.count(), 1)

    def test_cpf_duplicado_inclusive_formatado_e_entre_categorias(self):
        cpf = fabricas.proximo_cpf()
        self.assertEqual(self.client.post("/api/motoristas/", self.payload_motorista(cpf=cpf), format="json").status_code, 201)
        formatado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
        r = self.client.post("/api/atendentes/", {"nome": "Ana", "cpf": formatado, "telefone": "6133334444", "salario": "1"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("cpf", r.data)

    def test_cpf_invalido_salario_negativo_cnh_invalida(self):
        r = self.client.post("/api/motoristas/", self.payload_motorista(cpf="11111111111"), format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/motoristas/", self.payload_motorista(salario="-1"), format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.post("/api/motoristas/", self.payload_motorista(cnh="123"), format="json")
        self.assertEqual(r.status_code, 400)

    def test_campos_obrigatorios(self):
        r = self.client.post("/api/motoristas/", {"nome": "Sem dados"}, format="json")
        self.assertEqual(r.status_code, 400)
        for campo in ("cpf", "telefone", "cnh", "categoria_cnh", "salario"):
            self.assertIn(campo, r.data)

    def test_modelo_valida_fora_da_api(self):
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            Motorista.objects.create(nome="X", cpf="123", telefone="1", cnh="1", categoria_cnh="D", salario=1)
