from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from decimal import Decimal

from . import regras

validar_nao_negativo = MinValueValidator(Decimal("0"), message="O valor não pode ser negativo.")


def validar_cpf(valor):
    if not regras.cpf_valido(valor):
        raise ValidationError("CPF inválido.")


def validar_cnh(valor):
    try:
        regras.normalizar_cnh(valor)
    except ValueError as exc:
        raise ValidationError(str(exc))


def validar_telefone(valor):
    try:
        regras.normalizar_telefone(valor)
    except ValueError as exc:
        raise ValidationError(str(exc))
