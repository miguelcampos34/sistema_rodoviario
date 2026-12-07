"""Testes do cliente da API e da conversão de formulários (sem Tkinter/Django)."""
import sys
import unittest
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "frontend"))

from componentes import conversao  # noqa: E402
from componentes.campos import Campo, converter_campo  # noqa: E402
from services import api_client as ac  # noqa: E402


class RespostaFalsa:
    def __init__(self, status=200, corpo=None, json_invalido=False):
        self.status_code = status
        self._corpo = corpo
        self._invalido = json_invalido

    def json(self):
        if self._invalido:
            raise ValueError("sem json")
        return self._corpo


class SessaoFalsa:
    def __init__(self, resposta=None, erro=None):
        self.resposta, self.erro, self.chamadas = resposta, erro, []

    def request(self, metodo, url, **kw):
        self.chamadas.append((metodo, url, kw))
        if self.erro:
            raise self.erro
        return self.resposta


def cliente(resposta=None, erro=None, token=""):
    sessao = SessaoFalsa(resposta, erro)
    return ac.ApiClient("http://x/api", token=token, timeout=1, sessao=sessao), sessao


class ApiClientTests(unittest.TestCase):
    def test_listar_lista_e_paginada(self):
        c, s = cliente(RespostaFalsa(200, [{"id": 1}]))
        self.assertEqual(c.listar("passageiros", search="ana", vazio=""), [{"id": 1}])
        self.assertEqual(s.chamadas[0][1], "http://x/api/passageiros/")
        self.assertEqual(s.chamadas[0][2]["params"], {"search": "ana"})
        c, _ = cliente(RespostaFalsa(200, {"results": [{"id": 2}]}))
        self.assertEqual(c.listar("x"), [{"id": 2}])

    def test_formato_de_lista_invalido(self):
        c, _ = cliente(RespostaFalsa(200, "texto"))
        with self.assertRaises(ac.RespostaInvalida):
            c.listar("x")

    def test_crud_metodos_e_urls(self):
        c, s = cliente(RespostaFalsa(200, {"id": 5}))
        c.criar("onibus", {"a": 1}); c.atualizar("onibus", 5, {"a": 2}); c.obter("onibus", 5)
        c.acao("viagens", 3, "iniciar")
        self.assertEqual([x[0] for x in s.chamadas], ["POST", "PATCH", "GET", "POST"])
        self.assertEqual(s.chamadas[1][1], "http://x/api/onibus/5/")
        self.assertEqual(s.chamadas[3][1], "http://x/api/viagens/3/iniciar/")

    def test_excluir_204(self):
        c, _ = cliente(RespostaFalsa(204))
        self.assertIsNone(c.excluir("onibus", 1))

    def test_erro_de_validacao_formatado(self):
        c, _ = cliente(RespostaFalsa(400, {"cpf": ["CPF inválido."], "detail": ["Falhou"]}))
        with self.assertRaises(ac.ErroValidacao) as ctx:
            c.criar("passageiros", {})
        self.assertIn("Cpf: CPF inválido.", ctx.exception.mensagem)
        self.assertIn("Falhou", ctx.exception.mensagem)

    def test_mapeamento_de_status(self):
        casos = [(401, ac.ErroAutenticacao), (403, ac.ErroAutenticacao), (404, ac.ErroNaoEncontrado),
                 (409, ac.ErroRegra), (500, ac.ErroServidor), (418, ac.ErroAPI)]
        for status, classe in casos:
            c, _ = cliente(RespostaFalsa(status, {"detail": "msg"}))
            with self.assertRaises(classe):
                c.obter("x", 1)

    def test_resposta_html_de_erro_nao_quebra(self):
        c, _ = cliente(RespostaFalsa(500, json_invalido=True))
        with self.assertRaises(ac.ErroServidor):
            c.obter("x", 1)

    def test_sucesso_sem_json_e_resposta_invalida(self):
        c, _ = cliente(RespostaFalsa(200, json_invalido=True))
        with self.assertRaises(ac.RespostaInvalida):
            c.obter("x", 1)

    def test_falhas_de_rede(self):
        for erro in (requests.exceptions.ConnectionError(), requests.exceptions.ConnectTimeout(),
                     requests.exceptions.ReadTimeout(), requests.exceptions.RequestException("boom")):
            c, _ = cliente(erro=erro)
            with self.assertRaises(ac.ErroConexao):
                c.listar("x")

    def test_token_enviado(self):
        c, s = cliente(RespostaFalsa(200, []), token="abc")
        c.listar("x")
        self.assertEqual(s.chamadas[0][2]["headers"]["X-API-Token"], "abc")

    def test_saude(self):
        c, _ = cliente(RespostaFalsa(200, {"status": "ok"}))
        self.assertTrue(c.saude())
        c, _ = cliente(erro=requests.exceptions.ConnectionError())
        self.assertFalse(c.saude())
        c, _ = cliente(RespostaFalsa(200, {"status": "x"}))
        self.assertFalse(c.saude())


class ConversaoTests(unittest.TestCase):
    def test_decimal_br(self):
        self.assertEqual(str(conversao.parse_decimal("1.234,56")), "1234.56")
        self.assertEqual(str(conversao.parse_decimal("R$ 10,5")), "10.5")
        self.assertEqual(str(conversao.parse_decimal("99.9")), "99.9")
        with self.assertRaises(ValueError):
            conversao.parse_decimal("abc")

    def test_formatacoes(self):
        self.assertEqual(conversao.formatar_moeda("1234.5"), "R$ 1.234,50")
        self.assertEqual(conversao.formatar_moeda(None), "—")
        self.assertEqual(conversao.formatar_cpf("52998224725"), "529.982.247-25")
        self.assertEqual(conversao.formatar_telefone("61999990000"), "(61) 99999-0000")
        self.assertEqual(conversao.formatar_telefone("6133334444"), "(61) 3333-4444")
        self.assertEqual(conversao.formatar_duracao(150), "2h30")

    def test_datas(self):
        self.assertEqual(conversao.br_para_iso("10/12/2026 08:30"), "2026-12-10T08:30:00")
        self.assertEqual(conversao.iso_para_br("2026-12-10T08:30:00-03:00"), "10/12/2026 08:30")
        self.assertEqual(conversao.iso_para_br("2026-12-10T11:30:00Z"), "10/12/2026 11:30")
        with self.assertRaises(ValueError):
            conversao.br_para_iso("2026-12-10")

    def test_busca_normalizada(self):
        self.assertEqual(conversao.normalizar_busca("529.982.247-25"), "52998224725")
        self.assertEqual(conversao.normalizar_busca(" Ana "), "Ana")


class CamposTests(unittest.TestCase):
    def test_obrigatorio(self):
        with self.assertRaises(ValueError):
            converter_campo(Campo("n", "Nome", "texto", True), "  ")

    def test_inteiro_e_minimo(self):
        c = Campo("i", "Idade", "inteiro", True, minimo=0)
        self.assertEqual(converter_campo(c, "30"), 30)
        for ruim in ("abc", "-1", "1.5"):
            with self.assertRaises(ValueError):
                converter_campo(c, ruim)

    def test_decimal_envia_string(self):
        c = Campo("s", "Salário", "decimal", True, minimo=0)
        self.assertEqual(converter_campo(c, "2.500,75"), "2500.75")
        with self.assertRaises(ValueError):
            converter_campo(c, "-5")

    def test_opcionais_vazios(self):
        self.assertIsNone(converter_campo(Campo("d", "Dist", "decimal"), ""))
        self.assertEqual(converter_campo(Campo("t", "Obs", "longo"), ""), "")
        self.assertIsNone(converter_campo(Campo("r", "Rota", "relacao"), None))
        with self.assertRaises(ValueError):
            converter_campo(Campo("r", "Motorista", "relacao", True), None)

    def test_bool_e_escolha(self):
        self.assertTrue(converter_campo(Campo("b", "PCD", "bool"), True))
        self.assertEqual(converter_campo(Campo("e", "Tipo", "escolha", True), "D"), "D")

    def test_datahora(self):
        self.assertEqual(converter_campo(Campo("p", "Partida", "datahora", True), "10/12/2026 08:00"),
                         "2026-12-10T08:00:00")


if __name__ == "__main__":
    unittest.main()
