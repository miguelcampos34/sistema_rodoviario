"""Testes das regras de negócio puras (não exigem Django)."""
import sys
import unittest
from datetime import datetime
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from common import regras  # noqa: E402


class CPFTests(unittest.TestCase):
    def test_validos(self):
        for cpf in ("529.982.247-25", "52998224725", "111.444.777-35"):
            self.assertTrue(regras.cpf_valido(cpf), cpf)

    def test_invalidos(self):
        for cpf in ("", "123", "11111111111", "52998224726", "529.982.247-2x", None):
            self.assertFalse(regras.cpf_valido(cpf), cpf)

    def test_normalizar(self):
        self.assertEqual(regras.normalizar_cpf("529.982.247-25"), "52998224725")
        with self.assertRaises(ValueError):
            regras.normalizar_cpf("123")

    def test_cnh_e_telefone(self):
        self.assertEqual(regras.normalizar_cnh("123.456.789-01"), "12345678901")
        with self.assertRaises(ValueError):
            regras.normalizar_cnh("123")
        self.assertEqual(regras.normalizar_telefone("(61) 99999-0000"), "61999990000")
        with self.assertRaises(ValueError):
            regras.normalizar_telefone("9999")


class GratuidadeTests(unittest.TestCase):
    def test_fronteiras_de_idade(self):
        casos = {0: True, 5: True, 6: False, 64: False, 65: True, 90: True}
        for idade, isento in casos.items():
            self.assertEqual(regras.passageiro_isento(idade, False), isento, idade)

    def test_pcd_sempre_isento(self):
        self.assertTrue(regras.passageiro_isento(30, True))
        self.assertEqual(regras.motivo_gratuidade(30, True), "Pessoa com deficiência (PCD)")

    def test_motivos(self):
        self.assertIn("Idoso", regras.motivo_gratuidade(70, False))
        self.assertIn("Criança", regras.motivo_gratuidade(3, False))
        self.assertIsNone(regras.motivo_gratuidade(30, False))

    def test_valor_da_passagem(self):
        self.assertEqual(regras.calcular_valor_passagem("100.00", 30, False), Decimal("100.00"))
        self.assertEqual(regras.calcular_valor_passagem("100.00", 65, False), Decimal("0.00"))
        self.assertEqual(regras.calcular_valor_passagem("100.00", 5, False), Decimal("0.00"))
        self.assertEqual(regras.calcular_valor_passagem("100.00", 30, True), Decimal("0.00"))
        self.assertEqual(regras.calcular_valor_passagem("10.005", 30, False), Decimal("10.01"))

    def test_entradas_invalidas(self):
        with self.assertRaises(ValueError):
            regras.calcular_valor_passagem("-1", 30, False)
        with self.assertRaises(ValueError):
            regras.calcular_valor_passagem("abc", 30, False)
        with self.assertRaises(ValueError):
            regras.motivo_gratuidade(-1, False)
        with self.assertRaises(ValueError):
            regras.motivo_gratuidade(None, False)


class ViagemTests(unittest.TestCase):
    def test_sobreposicao(self):
        d = lambda h: datetime(2026, 12, 10, h)  # noqa: E731
        self.assertTrue(regras.intervalos_sobrepoem(d(8), d(12), d(10), d(14)))
        self.assertTrue(regras.intervalos_sobrepoem(d(8), d(12), d(9), d(10)))
        self.assertFalse(regras.intervalos_sobrepoem(d(8), d(12), d(12), d(14)))  # encostando não conflita
        self.assertFalse(regras.intervalos_sobrepoem(d(8), d(12), d(1), d(8)))

    def test_chegada(self):
        self.assertEqual(regras.calcular_chegada(datetime(2026, 12, 10, 8), 150), datetime(2026, 12, 10, 10, 30))

    def test_cnh_onibus(self):
        self.assertTrue(regras.categoria_cnh_habilita_onibus("d"))
        self.assertTrue(regras.categoria_cnh_habilita_onibus("E"))
        self.assertFalse(regras.categoria_cnh_habilita_onibus("B"))
        self.assertFalse(regras.categoria_cnh_habilita_onibus(None))

    def test_proximo_assento(self):
        self.assertEqual(regras.proximo_assento_livre(4, [1, 2]), 3)
        self.assertEqual(regras.proximo_assento_livre(4, [2]), 1)
        self.assertIsNone(regras.proximo_assento_livre(2, [1, 2]))


if __name__ == "__main__":
    unittest.main()
