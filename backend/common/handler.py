"""Tratamento centralizado de exceções da API.

Converte erros de validação do Django, violações de integridade e exclusões
protegidas em respostas JSON consistentes para o frontend Tkinter.
"""
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError
from django.db.models import ProtectedError
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def tratar_excecao(exc, context):
    if isinstance(exc, DjangoValidationError):
        if hasattr(exc, "error_dict"):
            detalhes = {
                ("detail" if chave == "__all__" else chave): list(msgs)
                for chave, msgs in exc.message_dict.items()
            }
        else:
            detalhes = {"detail": list(exc.messages)}
        exc = DRFValidationError(detail=detalhes)
    elif isinstance(exc, ProtectedError):
        return Response(
            {"detail": "Este registro está vinculado a outros registros (viagens, passagens...) e não pode ser excluído."},
            status=409,
        )
    elif isinstance(exc, IntegrityError):
        return Response(
            {"detail": "Violação de integridade dos dados (registro duplicado ou vinculado)."},
            status=409,
        )
    return exception_handler(exc, context)
