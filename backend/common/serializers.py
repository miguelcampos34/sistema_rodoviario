"""Campos de serializer reutilizáveis (normalização de CPF, CNH e telefone)."""
from rest_framework import serializers

from . import regras


class _CampoNormalizado(serializers.CharField):
    normalizador = None

    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", 20)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        valor = super().to_internal_value(data)
        try:
            return type(self).normalizador(valor)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc))


class CampoCPF(_CampoNormalizado):
    normalizador = staticmethod(regras.normalizar_cpf)


class CampoCNH(_CampoNormalizado):
    normalizador = staticmethod(regras.normalizar_cnh)


class CampoTelefone(_CampoNormalizado):
    normalizador = staticmethod(regras.normalizar_telefone)
