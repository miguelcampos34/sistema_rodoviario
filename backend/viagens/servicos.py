"""Casos de uso de viagens e passagens (todas as operações são atômicas)."""
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound

from common import regras
from common.excecoes import EstadoInvalidoError, RegraNegocioError
from companhia.models import MovimentoFinanceiro
from companhia.servicos import exigir_companhia, registrar_movimento
from passageiros.models import Passageiro

from .models import Passagem, Viagem


def _viagem_bloqueada(viagem_id):
    try:
        return Viagem.objects.select_for_update().select_related("onibus", "motorista").get(pk=viagem_id)
    except Viagem.DoesNotExist:
        raise NotFound("Viagem não encontrada.")


@transaction.atomic
def vender_passagem(viagem_id, passageiro_id, assento=None):
    viagem = _viagem_bloqueada(viagem_id)
    if viagem.status != Viagem.Status.AGENDADA:
        raise EstadoInvalidoError(
            f"Só é possível vender passagens de viagens agendadas (status atual: {viagem.get_status_display()})."
        )
    try:
        passageiro = Passageiro.objects.get(pk=passageiro_id)
    except Passageiro.DoesNotExist:
        raise NotFound("Passageiro não encontrado.")

    ativas = viagem.passagens.filter(status=Passagem.Status.ATIVA)
    ocupados = set(ativas.values_list("assento", flat=True))
    capacidade = viagem.onibus.capacidade
    if len(ocupados) >= capacidade:
        raise RegraNegocioError("Viagem lotada: a capacidade do ônibus foi atingida.")
    if ativas.filter(passageiro=passageiro).exists():
        raise RegraNegocioError("Este passageiro já possui passagem ativa nesta viagem.")

    if assento is None:
        assento = regras.proximo_assento_livre(capacidade, ocupados)
    else:
        if assento < 1 or assento > capacidade:
            raise RegraNegocioError(f"Assento inválido: escolha de 1 a {capacidade}.")
        if assento in ocupados:
            raise RegraNegocioError(f"O assento {assento} já está ocupado.")

    preco_base = viagem.preco_passagem
    valor = regras.calcular_valor_passagem(preco_base, passageiro.idade, passageiro.pcd)
    motivo = regras.motivo_gratuidade(passageiro.idade, passageiro.pcd)
    companhia = exigir_companhia() if valor > 0 else None

    passagem = Passagem.objects.create(
        viagem=viagem,
        passageiro=passageiro,
        assento=assento,
        preco_base=preco_base,
        valor_pago=valor,
        gratuita=motivo is not None,
        motivo_gratuidade=motivo or "",
    )
    if valor > 0:
        registrar_movimento(
            companhia.pk,
            MovimentoFinanceiro.Tipo.RECEITA_PASSAGEM,
            valor,
            descricao=f"Passagem #{passagem.pk} - {viagem}",
            referencia=f"passagem:{passagem.pk}",
        )
    viagem.onibus.sincronizar_ocupacao()
    return passagem


@transaction.atomic
def cancelar_passagem(passagem_id):
    try:
        passagem = Passagem.objects.select_for_update().select_related("viagem").get(pk=passagem_id)
    except Passagem.DoesNotExist:
        raise NotFound("Passagem não encontrada.")
    if passagem.status != Passagem.Status.ATIVA:
        raise EstadoInvalidoError("A passagem já está cancelada.")
    viagem = _viagem_bloqueada(passagem.viagem_id)
    if viagem.status != Viagem.Status.AGENDADA:
        raise EstadoInvalidoError("Só é possível cancelar passagens de viagens agendadas.")

    passagem.status = Passagem.Status.CANCELADA
    passagem.cancelada_em = timezone.now()
    passagem.save()
    if passagem.valor_pago > 0:
        registrar_movimento(
            exigir_companhia().pk,
            MovimentoFinanceiro.Tipo.ESTORNO_PASSAGEM,
            passagem.valor_pago,
            descricao=f"Estorno da passagem #{passagem.pk}",
            referencia=f"passagem:{passagem.pk}",
        )
    viagem.onibus.sincronizar_ocupacao()
    return passagem


def _mudar_status(viagem_id, permitido_de, novo, mensagem):
    viagem = _viagem_bloqueada(viagem_id)
    if viagem.status not in permitido_de:
        raise EstadoInvalidoError(f"{mensagem} (status atual: {viagem.get_status_display()}).")
    viagem.status = novo
    viagem.save()
    viagem.onibus.sincronizar_ocupacao()
    return viagem


@transaction.atomic
def iniciar_viagem(viagem_id):
    return _mudar_status(
        viagem_id, (Viagem.Status.AGENDADA,), Viagem.Status.EM_ANDAMENTO,
        "Só é possível iniciar viagens agendadas",
    )


@transaction.atomic
def concluir_viagem(viagem_id):
    return _mudar_status(
        viagem_id, (Viagem.Status.EM_ANDAMENTO,), Viagem.Status.CONCLUIDA,
        "Só é possível concluir viagens em andamento",
    )


@transaction.atomic
def cancelar_viagem(viagem_id):
    viagem = _viagem_bloqueada(viagem_id)
    if viagem.status != Viagem.Status.AGENDADA:
        raise EstadoInvalidoError(
            f"Só é possível cancelar viagens agendadas (status atual: {viagem.get_status_display()})."
        )
    for passagem in viagem.passagens.filter(status=Passagem.Status.ATIVA):
        cancelar_passagem(passagem.pk)
    return _mudar_status(viagem_id, (Viagem.Status.AGENDADA,), Viagem.Status.CANCELADA, "Cancelamento inválido")
