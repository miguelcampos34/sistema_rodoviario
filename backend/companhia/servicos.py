"""Serviços financeiros da companhia (única porta de entrada para alterar a verba)."""
import re
from decimal import Decimal

from django.db import transaction

from common import regras
from common.excecoes import RegraNegocioError

from .models import Companhia, MovimentoFinanceiro


@transaction.atomic
def registrar_movimento(companhia_id, tipo, valor, descricao="", referencia=""):
    """Aplica um crédito/débito à verba e registra o movimento, atomicamente."""
    valor = regras.arredondar(valor)
    if valor <= 0:
        raise RegraNegocioError("O valor do movimento deve ser maior que zero.")
    companhia = Companhia.objects.select_for_update().get(pk=companhia_id)
    if tipo in MovimentoFinanceiro.DEBITOS:
        if companhia.verba < valor:
            raise RegraNegocioError(
                f"Verba insuficiente: disponível R$ {companhia.verba}, necessário R$ {valor}."
            )
        nova_verba = companhia.verba - valor
    elif tipo in MovimentoFinanceiro.CREDITOS:
        nova_verba = companhia.verba + valor
    else:
        raise RegraNegocioError(f"Tipo de movimento desconhecido: {tipo}.")
    companhia.verba = nova_verba
    companhia.save()
    return MovimentoFinanceiro.objects.create(
        companhia=companhia,
        tipo=tipo,
        valor=valor,
        saldo_apos=nova_verba,
        descricao=descricao[:200],
        referencia=referencia[:60],
    )


@transaction.atomic
def pagar_folha(companhia, competencia):
    """Debita da verba a folha mensal (soma dos salários dos funcionários ativos)."""
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", competencia or ""):
        raise RegraNegocioError("Competência inválida. Use o formato AAAA-MM (ex.: 2026-12).")
    referencia = f"folha:{competencia}"
    if MovimentoFinanceiro.objects.filter(
        companhia=companhia, tipo=MovimentoFinanceiro.Tipo.FOLHA, referencia=referencia
    ).exists():
        raise RegraNegocioError(f"A folha da competência {competencia} já foi paga.")
    total = companhia.folha_mensal
    if total <= 0:
        raise RegraNegocioError("Não há salários a pagar (nenhum funcionário ativo com salário).")
    return registrar_movimento(
        companhia.pk,
        MovimentoFinanceiro.Tipo.FOLHA,
        total,
        descricao=f"Folha de pagamento {competencia}",
        referencia=referencia,
    )


def exigir_companhia():
    companhia = Companhia.principal()
    if companhia is None:
        raise RegraNegocioError("Cadastre os dados da companhia antes de realizar esta operação.")
    return companhia
