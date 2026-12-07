from django.core.exceptions import ValidationError
from django.db import models

from common import regras
from common.modelos import ModeloBase
from common.validadores import validar_cnh, validar_cpf, validar_nao_negativo, validar_telefone


class CategoriaFuncionario(models.TextChoices):
    MOTORISTA = "MOTORISTA", "Motorista"
    ATENDENTE = "ATENDENTE", "Atendente"


class Funcionario(ModeloBase):
    """Funcionário genérico. Motorista herda (multi-table); Atendente é um proxy."""

    nome = models.CharField(max_length=120)
    cpf = models.CharField(max_length=14, unique=True, validators=[validar_cpf])
    telefone = models.CharField(max_length=20, validators=[validar_telefone])
    cargo = models.CharField(max_length=60, blank=True)
    categoria = models.CharField(max_length=10, choices=CategoriaFuncionario.choices)
    salario = models.DecimalField(max_digits=12, decimal_places=2, validators=[validar_nao_negativo])
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome

    def clean(self):
        self.nome = (self.nome or "").strip()
        if not self.nome:
            raise ValidationError({"nome": "Informe o nome."})
        try:
            self.cpf = regras.normalizar_cpf(self.cpf)
        except ValueError:
            pass  # o validador de campo já reportou o erro
        try:
            self.telefone = regras.normalizar_telefone(self.telefone)
        except ValueError:
            pass


class Motorista(Funcionario):
    CATEGORIAS_CNH = [(c, c) for c in ("A", "B", "C", "D", "E", "AB", "AC", "AD", "AE")]

    cnh = models.CharField(max_length=11, unique=True, validators=[validar_cnh])
    categoria_cnh = models.CharField(max_length=2, choices=CATEGORIAS_CNH)

    class Meta:
        verbose_name = "motorista"

    def save(self, *args, **kwargs):
        self.categoria = CategoriaFuncionario.MOTORISTA
        if not self.cargo:
            self.cargo = "Motorista"
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        try:
            self.cnh = regras.normalizar_cnh(self.cnh)
        except ValueError:
            pass

    @property
    def habilitado_para_onibus(self):
        return regras.categoria_cnh_habilita_onibus(self.categoria_cnh)


class AtendenteManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(categoria=CategoriaFuncionario.ATENDENTE)


class Atendente(Funcionario):
    objects = AtendenteManager()

    class Meta:
        proxy = True
        verbose_name = "atendente"

    def save(self, *args, **kwargs):
        self.categoria = CategoriaFuncionario.ATENDENTE
        if not self.cargo:
            self.cargo = "Atendente"
        super().save(*args, **kwargs)
