from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator
from django.db import models

from common import regras
from common.modelos import ModeloBase
from common.validadores import validar_cpf, validar_telefone


class Passageiro(ModeloBase):
    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=14, unique=True, validators=[validar_cpf])
    telefone = models.CharField(max_length=20, validators=[validar_telefone])
    idade = models.PositiveSmallIntegerField(validators=[MaxValueValidator(120)])
    pcd = models.BooleanField(default=False, verbose_name="pessoa com deficiência")

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return f"{self.nome} ({self.cpf})"

    @property
    def motivo_gratuidade(self):
        return regras.motivo_gratuidade(self.idade, self.pcd) or ""

    @property
    def gratuito(self):
        return regras.passageiro_isento(self.idade, self.pcd)

    def clean(self):
        self.nome = (self.nome or "").strip()
        if not self.nome:
            raise ValidationError({"nome": "Informe o nome do passageiro."})
        try:
            self.cpf = regras.normalizar_cpf(self.cpf)
        except ValueError:
            pass
        try:
            self.telefone = regras.normalizar_telefone(self.telefone)
        except ValueError:
            pass
