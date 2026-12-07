from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from common.modelos import ModeloBase
from common.regras import STATUS_VIAGEM_ATIVOS
from common.validadores import validar_nao_negativo


class Onibus(ModeloBase):
    class Tipo(models.TextChoices):
        INTERESTADUAL = "INTERESTADUAL", "Interestadual"
        RODOVIARIO = "RODOVIARIO", "Rodoviário (preço fixo)"

    numero = models.CharField("número de identificação", max_length=20, unique=True)
    tipo = models.CharField(max_length=15, choices=Tipo.choices, default=Tipo.INTERESTADUAL)
    capacidade = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(100)])
    assentos_ocupados = models.PositiveIntegerField(default=0)
    preco_passagem = models.DecimalField(max_digits=10, decimal_places=2, validators=[validar_nao_negativo])
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["numero"]
        verbose_name = "ônibus"
        verbose_name_plural = "ônibus"

    def __str__(self):
        return f"Ônibus {self.numero}"

    @property
    def assentos_disponiveis(self):
        return max((self.capacidade or 0) - (self.assentos_ocupados or 0), 0)

    @property
    def preco_fixo(self):
        return self.preco_passagem if self.tipo == self.Tipo.RODOVIARIO else None

    def clean(self):
        self.numero = (self.numero or "").strip()
        if not self.numero:
            raise ValidationError({"numero": "Informe o número de identificação."})
        erros = {}
        if self.capacidade is not None and self.assentos_ocupados is not None:
            if self.assentos_ocupados > self.capacidade:
                erros["assentos_ocupados"] = "Os assentos ocupados não podem exceder a capacidade."
        if self.pk and self.capacidade:
            maior = max(
                (v.assentos_ocupados for v in self.viagens.filter(status__in=STATUS_VIAGEM_ATIVOS)),
                default=0,
            )
            if self.capacidade < maior:
                erros["capacidade"] = (
                    f"Há viagem ativa com {maior} passagens vendidas; a capacidade não pode ser menor."
                )
        if erros:
            raise ValidationError(erros)

    def sincronizar_ocupacao(self):
        """Reflete em `assentos_ocupados` a ocupação da viagem ativa mais próxima."""
        viagem = self.viagens.filter(status__in=STATUS_VIAGEM_ATIVOS).order_by("partida").first()
        ocupados = viagem.assentos_ocupados if viagem else 0
        if ocupados != self.assentos_ocupados:
            type(self).objects.filter(pk=self.pk).update(assentos_ocupados=ocupados)
            self.assentos_ocupados = ocupados
