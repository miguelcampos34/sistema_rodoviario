from datetime import datetime
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from common import regras
from common.modelos import ModeloBase
from common.validadores import validar_nao_negativo
from companhia.models import Rota
from funcionarios.models import Motorista
from onibus.models import Onibus
from passageiros.models import Passageiro


class Viagem(ModeloBase):
    class Tipo(models.TextChoices):
        INTERESTADUAL = "INTERESTADUAL", "Interestadual"
        RODOVIARIA = "RODOVIARIA", "Rodoviária"

    class Status(models.TextChoices):
        AGENDADA = "AGENDADA", "Agendada"
        EM_ANDAMENTO = "EM_ANDAMENTO", "Em andamento"
        CONCLUIDA = "CONCLUIDA", "Concluída"
        CANCELADA = "CANCELADA", "Cancelada"

    tipo = models.CharField(max_length=15, choices=Tipo.choices, default=Tipo.INTERESTADUAL)
    rota = models.ForeignKey(Rota, null=True, blank=True, on_delete=models.SET_NULL, related_name="viagens")
    origem = models.CharField(max_length=80, blank=True)
    destino = models.CharField(max_length=80, blank=True)
    distancia_km = models.DecimalField(
        max_digits=8, decimal_places=1, null=True, blank=True, validators=[validar_nao_negativo]
    )
    duracao_minutos = models.PositiveIntegerField(null=True, blank=True, validators=[MinValueValidator(1)])
    motorista = models.ForeignKey(Motorista, on_delete=models.PROTECT, related_name="viagens")
    onibus = models.ForeignKey(Onibus, on_delete=models.PROTECT, related_name="viagens")
    preco_passagem = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True, validators=[validar_nao_negativo]
    )
    partida = models.DateTimeField()
    chegada = models.DateTimeField(null=True, blank=True, editable=False)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.AGENDADA)

    class Meta:
        ordering = ["-partida"]

    def __str__(self):
        partida = self.partida
        if isinstance(partida, datetime):
            if timezone.is_aware(partida):
                partida = timezone.localtime(partida)
            return f"{self.origem} → {self.destino} ({partida:%d/%m/%Y %H:%M})"
        return f"{self.origem} → {self.destino}"

    # ------------------------------------------------------------ propriedades
    @property
    def assentos_ocupados(self):
        if not self.pk:
            return 0
        return self.passagens.filter(status=Passagem.Status.ATIVA).count()

    @property
    def capacidade(self):
        return self.onibus.capacidade if self.onibus_id else 0

    @property
    def assentos_disponiveis(self):
        return max(self.capacidade - self.assentos_ocupados, 0)

    @property
    def esta_ativa(self):
        return self.status in regras.STATUS_VIAGEM_ATIVOS

    # -------------------------------------------------------------- validação
    def clean(self):
        erros = {}
        if self.rota_id:
            rota = self.rota
            self.origem = self.origem or rota.origem
            self.destino = self.destino or rota.destino
            if self.distancia_km is None:
                self.distancia_km = rota.distancia_km
            if self.duracao_minutos is None:
                self.duracao_minutos = rota.duracao_minutos
        self.origem = (self.origem or "").strip()
        self.destino = (self.destino or "").strip()

        if not self.origem:
            erros["origem"] = "Informe a origem."
        if not self.destino:
            erros["destino"] = "Informe o destino."
        if self.origem and self.destino and self.origem.lower() == self.destino.lower():
            erros["destino"] = "Origem e destino devem ser diferentes."
        if not self.duracao_minutos:
            erros["duracao_minutos"] = "Informe a duração estimada (em minutos)."
        if self.tipo == self.Tipo.INTERESTADUAL and not self.distancia_km:
            erros["distancia_km"] = "Informe a distância (viagens interestaduais)."
        if self.distancia_km is None:
            self.distancia_km = Decimal("0.0")

        if self.onibus_id:
            onibus = self.onibus
            tipo_esperado = (
                Onibus.Tipo.INTERESTADUAL if self.tipo == self.Tipo.INTERESTADUAL else Onibus.Tipo.RODOVIARIO
            )
            if onibus.tipo != tipo_esperado:
                erros["onibus"] = f"Este tipo de viagem exige um ônibus do tipo {tipo_esperado.label}."
            elif not onibus.ativo:
                erros["onibus"] = "O ônibus selecionado está inativo."
            if self.tipo == self.Tipo.RODOVIARIA:
                self.preco_passagem = onibus.preco_passagem  # preço fixo
            elif self.preco_passagem is None:
                self.preco_passagem = onibus.preco_passagem
            if self.pk and "onibus" not in erros and self.assentos_ocupados > onibus.capacidade:
                erros["onibus"] = "O ônibus não comporta as passagens já vendidas para esta viagem."

        if self.motorista_id:
            motorista = self.motorista
            if not motorista.ativo:
                erros["motorista"] = "O motorista selecionado está inativo."
            elif not motorista.habilitado_para_onibus:
                erros["motorista"] = "A categoria da CNH não habilita a condução de ônibus (exige D ou E)."

        if isinstance(self.partida, datetime) and self.duracao_minutos:
            self.chegada = regras.calcular_chegada(self.partida, self.duracao_minutos)
            if self.status in regras.STATUS_VIAGEM_ATIVOS:
                outras = (
                    Viagem.objects.filter(
                        status__in=regras.STATUS_VIAGEM_ATIVOS,
                        partida__lt=self.chegada,
                        chegada__gt=self.partida,
                    )
                    .exclude(pk=self.pk)
                )
                if self.motorista_id and "motorista" not in erros:
                    conflito = outras.filter(motorista_id=self.motorista_id).first()
                    if conflito:
                        erros["motorista"] = f"Motorista já associado a outra viagem simultânea ({conflito})."
                if self.onibus_id and "onibus" not in erros:
                    conflito = outras.filter(onibus_id=self.onibus_id).first()
                    if conflito:
                        erros["onibus"] = f"Ônibus já utilizado em outra viagem simultânea ({conflito})."
        if erros:
            raise ValidationError(erros)


class Passagem(ModeloBase):
    class Status(models.TextChoices):
        ATIVA = "ATIVA", "Ativa"
        CANCELADA = "CANCELADA", "Cancelada"

    viagem = models.ForeignKey(Viagem, on_delete=models.PROTECT, related_name="passagens")
    passageiro = models.ForeignKey(Passageiro, on_delete=models.PROTECT, related_name="passagens")
    assento = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    preco_base = models.DecimalField(max_digits=10, decimal_places=2, validators=[validar_nao_negativo])
    valor_pago = models.DecimalField(max_digits=10, decimal_places=2, validators=[validar_nao_negativo])
    gratuita = models.BooleanField(default=False)
    motivo_gratuidade = models.CharField(max_length=60, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ATIVA)
    cancelada_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-criado_em", "-id"]

    def __str__(self):
        return f"Passagem #{self.pk} - poltrona {self.assento}"

    def clean(self):
        erros = {}
        if self.valor_pago is not None and self.preco_base is not None and self.valor_pago > self.preco_base:
            erros["valor_pago"] = "O valor pago não pode exceder o preço base."
        if self.gratuita and self.valor_pago:
            erros["valor_pago"] = "Passagem gratuita deve ter valor pago igual a zero."
        if self.viagem_id and self.assento and self.assento > self.viagem.capacidade:
            erros["assento"] = "O assento excede a capacidade do ônibus."
        if erros:
            raise ValidationError(erros)
