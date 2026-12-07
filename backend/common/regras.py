"""Regras de negócio PURAS (sem dependência de Django).

Toda regra que precisa ser consistente entre modelos, serviços e testes fica aqui,
de forma centralizada. Em especial: a regra de gratuidade das passagens.
"""
import re
from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

IDADE_MINIMA_GRATUIDADE_IDOSO = 65
IDADE_MAXIMA_GRATUIDADE_CRIANCA = 5
CATEGORIAS_CNH_ONIBUS = ("D", "E")
STATUS_VIAGEM_ATIVOS = ("AGENDADA", "EM_ANDAMENTO")
CENTAVOS = Decimal("0.01")


# ----------------------------------------------------------------- documentos
def somente_digitos(valor):
    return re.sub(r"\D", "", "" if valor is None else str(valor))


def _digito_cpf(parcial):
    pesos = range(len(parcial) + 1, 1, -1)
    soma = sum(int(d) * p for d, p in zip(parcial, pesos))
    resto = (soma * 10) % 11
    return str(0 if resto == 10 else resto)


def digitos_verificadores_cpf(nove_digitos):
    d1 = _digito_cpf(nove_digitos)
    d2 = _digito_cpf(nove_digitos + d1)
    return d1 + d2


def cpf_valido(cpf):
    d = somente_digitos(cpf)
    if len(d) != 11 or d == d[0] * 11:
        return False
    return d[9:] == digitos_verificadores_cpf(d[:9])


def normalizar_cpf(cpf):
    """Retorna o CPF apenas com dígitos ou levanta ValueError."""
    d = somente_digitos(cpf)
    if not cpf_valido(d):
        raise ValueError("CPF inválido.")
    return d


def normalizar_cnh(cnh):
    d = somente_digitos(cnh)
    if len(d) != 11:
        raise ValueError("A CNH deve conter 11 dígitos.")
    return d


def normalizar_telefone(telefone):
    d = somente_digitos(telefone)
    if len(d) not in (10, 11):
        raise ValueError("Telefone inválido: informe DDD + 8 ou 9 dígitos.")
    return d


# ------------------------------------------------------------------- dinheiro
def para_decimal(valor):
    try:
        return Decimal(str(valor))
    except (InvalidOperation, ValueError):
        raise ValueError(f"Valor numérico inválido: {valor!r}")


def arredondar(valor):
    return para_decimal(valor).quantize(CENTAVOS, rounding=ROUND_HALF_UP)


# ------------------------------------------------------------------ gratuidade
def motivo_gratuidade(idade, pcd):
    """Motivo da gratuidade ou None se o passageiro paga a passagem."""
    if idade is None or int(idade) < 0:
        raise ValueError("Idade inválida.")
    idade = int(idade)
    if idade >= IDADE_MINIMA_GRATUIDADE_IDOSO:
        return "Idoso (65 anos ou mais)"
    if idade <= IDADE_MAXIMA_GRATUIDADE_CRIANCA:
        return "Criança de até 5 anos"
    if pcd:
        return "Pessoa com deficiência (PCD)"
    return None


def passageiro_isento(idade, pcd):
    return motivo_gratuidade(idade, pcd) is not None


def calcular_valor_passagem(preco_base, idade, pcd):
    """ÚNICO ponto de cálculo do valor devido por um passageiro."""
    preco = para_decimal(preco_base)
    if preco < 0:
        raise ValueError("O preço da passagem não pode ser negativo.")
    if passageiro_isento(idade, pcd):
        return Decimal("0.00")
    return arredondar(preco)


# ----------------------------------------------------------------- viagens
def intervalos_sobrepoem(a_ini, a_fim, b_ini, b_fim):
    return a_ini < b_fim and a_fim > b_ini


def calcular_chegada(partida, duracao_minutos):
    return partida + timedelta(minutes=int(duracao_minutos))


def categoria_cnh_habilita_onibus(categoria):
    return (categoria or "").strip().upper() in CATEGORIAS_CNH_ONIBUS


def proximo_assento_livre(capacidade, ocupados):
    ocupados = set(ocupados)
    for numero in range(1, int(capacidade) + 1):
        if numero not in ocupados:
            return numero
    return None
