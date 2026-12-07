"""Cliente HTTP da API REST do backend Django.

Traduz respostas HTTP em dados Python e erros HTTP/rede em exceções com mensagens
claras para o usuário final (falha de conexão, autenticação, validação, etc.).
"""
import requests
from requests import exceptions as req_exc

from . import config


class ErroAPI(Exception):
    def __init__(self, mensagem, status=None, detalhes=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status
        self.detalhes = detalhes


class ErroConexao(ErroAPI):
    """Backend indisponível, recusou a conexão ou excedeu o tempo limite."""


class ErroAutenticacao(ErroAPI):
    """Token ausente ou inválido (HTTP 401/403)."""


class ErroValidacao(ErroAPI):
    """Dados rejeitados pelo backend (HTTP 400)."""


class ErroNaoEncontrado(ErroAPI):
    """Registro inexistente (HTTP 404)."""


class ErroRegra(ErroAPI):
    """Operação incompatível com o estado do registro (HTTP 409)."""


class ErroServidor(ErroAPI):
    """Falha interna do backend (HTTP 5xx)."""


class RespostaInvalida(ErroAPI):
    """O backend respondeu algo que não é JSON no formato esperado."""


def rotulo_campo(chave):
    return str(chave).replace("_", " ").capitalize()


def formatar_erros(dados):
    """Converte o JSON de erro do DRF em texto legível."""
    if isinstance(dados, dict):
        linhas = []
        for chave, valor in dados.items():
            texto = formatar_erros(valor)
            if chave in ("detail", "non_field_errors"):
                linhas.append(texto)
            else:
                linhas.append(f"• {rotulo_campo(chave)}: {texto}")
        return "\n".join(linhas)
    if isinstance(dados, (list, tuple)):
        return "; ".join(formatar_erros(i) for i in dados)
    return str(dados)


class ApiClient:
    def __init__(self, base_url=None, token=None, timeout=None, sessao=None):
        self.base_url = (base_url or config.API_URL).rstrip("/")
        self.token = config.API_TOKEN if token is None else token
        self.timeout = timeout or config.API_TIMEOUT
        self.sessao = sessao or requests.Session()

    # ------------------------------------------------------------- infra
    def _headers(self):
        cabecalhos = {"Accept": "application/json"}
        if self.token:
            cabecalhos["X-API-Token"] = self.token
        return cabecalhos

    def _url(self, *partes):
        caminho = "/".join(str(p).strip("/") for p in partes if p not in (None, ""))
        return f"{self.base_url}/{caminho}/"

    def _requisitar(self, metodo, partes, params=None, dados=None):
        url = self._url(*partes)
        try:
            resposta = self.sessao.request(
                metodo, url, params=params, json=dados, headers=self._headers(), timeout=self.timeout
            )
        except req_exc.Timeout:
            raise ErroConexao("O backend demorou demais para responder. Tente novamente.")
        except req_exc.ConnectionError:
            raise ErroConexao(
                "Não foi possível conectar ao backend. Verifique se o servidor Django está em execução."
            )
        except req_exc.RequestException as exc:
            raise ErroConexao(f"Falha de comunicação com o backend: {exc}")
        return self._tratar(resposta)

    @staticmethod
    def _json(resposta):
        try:
            return resposta.json()
        except ValueError:
            return None

    def _tratar(self, resposta):
        status = resposta.status_code
        if status == 204:
            return None
        corpo = self._json(resposta)
        if 200 <= status < 300:
            if corpo is None:
                raise RespostaInvalida("O backend retornou uma resposta que não é JSON válido.", status)
            return corpo
        mensagem = formatar_erros(corpo) if corpo not in (None, "", {}) else ""
        if status == 400:
            raise ErroValidacao(mensagem or "Dados inválidos.", status, corpo)
        if status in (401, 403):
            raise ErroAutenticacao(
                mensagem or "Acesso negado. Verifique o API_TOKEN configurado.", status, corpo
            )
        if status == 404:
            raise ErroNaoEncontrado(mensagem or "Registro não encontrado.", status, corpo)
        if status == 409:
            raise ErroRegra(mensagem or "Operação incompatível com o estado atual.", status, corpo)
        if status >= 500:
            raise ErroServidor("Erro interno no backend. Consulte o terminal do servidor.", status, corpo)
        raise ErroAPI(mensagem or f"Erro inesperado (HTTP {status}).", status, corpo)

    # --------------------------------------------------------------- CRUD
    def listar(self, recurso, **filtros):
        params = {k: v for k, v in filtros.items() if v not in (None, "")}
        corpo = self._requisitar("GET", (recurso,), params=params)
        if isinstance(corpo, dict) and isinstance(corpo.get("results"), list):
            return corpo["results"]
        if isinstance(corpo, list):
            return corpo
        raise RespostaInvalida("Formato de lista inesperado retornado pelo backend.")

    def obter(self, recurso, pk):
        return self._objeto(self._requisitar("GET", (recurso, pk)))

    def criar(self, recurso, dados):
        return self._objeto(self._requisitar("POST", (recurso,), dados=dados))

    def atualizar(self, recurso, pk, dados):
        return self._objeto(self._requisitar("PATCH", (recurso, pk), dados=dados))

    def excluir(self, recurso, pk):
        self._requisitar("DELETE", (recurso, pk))

    def acao(self, recurso, pk, nome, dados=None, metodo="POST"):
        return self._requisitar(metodo, (recurso, pk, nome), dados=dados)

    def obter_simples(self, *partes):
        """GET em endpoints sem recurso/pk (ex.: 'dashboard')."""
        return self._objeto(self._requisitar("GET", partes))

    @staticmethod
    def _objeto(corpo):
        if not isinstance(corpo, (dict, list)):
            raise RespostaInvalida("Resposta inesperada do backend.")
        return corpo

    def saude(self):
        """True se o backend responde; nunca levanta exceção."""
        try:
            corpo = self._requisitar("GET", ("saude",))
            return isinstance(corpo, dict) and corpo.get("status") == "ok"
        except ErroAPI:
            return False
