import hmac
import os

from rest_framework.permissions import BasePermission


class TokenOpcional(BasePermission):
    """Se API_TOKEN estiver definido no ambiente, exige o cabeçalho X-API-Token."""

    message = "Token de acesso inválido ou ausente."

    def has_permission(self, request, view):
        token = os.environ.get("API_TOKEN", "")
        if not token:
            return True
        enviado = request.headers.get("X-API-Token", "")
        return hmac.compare_digest(enviado.encode(), token.encode())
