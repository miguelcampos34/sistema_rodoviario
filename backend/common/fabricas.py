"""Funções auxiliares para criar dados válidos (testes e carga de demonstração)."""
import itertools
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from . import regras

_semente = itertools.count(123450)


def cpf_valido(semente):
    base = f"{semente:09d}"
    return base + regras.digitos_verificadores_cpf(base)


def proximo_cpf():
    while True:
        cpf = cpf_valido(next(_semente))
        if regras.cpf_valido(cpf):
            return cpf


def criar_companhia(**kw):
    from companhia.models import Companhia
    from companhia.servicos import registrar_movimento
    from companhia.models import MovimentoFinanceiro

    verba = kw.pop("verba", Decimal("10000.00"))
    dados = dict(nome="Viação Teste", quantidade_funcionarios=10, salario_base=Decimal("2500.00"))
    dados.update(kw)
    companhia = Companhia.objects.create(**dados)
    if verba > 0:
        registrar_movimento(companhia.pk, MovimentoFinanceiro.Tipo.AJUSTE_CREDITO, verba, "Verba inicial")
        companhia.refresh_from_db()
    return companhia


def criar_motorista(**kw):
    from funcionarios.models import Motorista

    n = next(_semente)
    dados = dict(
        nome=f"Motorista {n}", cpf=proximo_cpf(), telefone="61999990000",
        cnh=f"{n:011d}", categoria_cnh="D", salario=Decimal("4000.00"),
    )
    dados.update(kw)
    return Motorista.objects.create(**dados)


def criar_atendente(**kw):
    from funcionarios.models import Atendente

    dados = dict(nome="Atendente Teste", cpf=proximo_cpf(), telefone="6133334444", salario=Decimal("2000.00"))
    dados.update(kw)
    return Atendente.objects.create(**dados)


def criar_onibus(**kw):
    from onibus.models import Onibus

    n = next(_semente)
    dados = dict(numero=f"B{n}", capacidade=4, preco_passagem=Decimal("100.00"), tipo=Onibus.Tipo.INTERESTADUAL)
    dados.update(kw)
    return Onibus.objects.create(**dados)


def criar_passageiro(**kw):
    from passageiros.models import Passageiro

    dados = dict(nome="Passageiro Teste", cpf=proximo_cpf(), telefone="61988887777", idade=30, pcd=False)
    dados.update(kw)
    return Passageiro.objects.create(**dados)


def criar_viagem(motorista=None, onibus=None, partida=None, **kw):
    from viagens.models import Viagem

    dados = dict(
        tipo=Viagem.Tipo.INTERESTADUAL, origem="Brasília - DF", destino="São Paulo - SP",
        distancia_km=Decimal("1015.0"), duracao_minutos=900,
        motorista=motorista or criar_motorista(), onibus=onibus or criar_onibus(),
        partida=partida or (timezone.now() + timedelta(days=2)),
    )
    dados.update(kw)
    return Viagem.objects.create(**dados)
