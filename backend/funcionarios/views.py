from rest_framework import viewsets

from .models import Atendente, Funcionario, Motorista
from .serializers import AtendenteSerializer, FuncionarioSerializer, MotoristaSerializer


class _FiltroAtivoMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        ativo = self.request.query_params.get("ativo")
        if ativo in ("true", "false"):
            qs = qs.filter(ativo=(ativo == "true"))
        return qs


class FuncionarioViewSet(_FiltroAtivoMixin, viewsets.ReadOnlyModelViewSet):
    """Listagem geral (somente leitura) de todas as categorias."""

    queryset = Funcionario.objects.all()
    serializer_class = FuncionarioSerializer
    search_fields = ["nome", "cpf", "cargo", "telefone"]

    def get_queryset(self):
        qs = super().get_queryset()
        categoria = self.request.query_params.get("categoria")
        return qs.filter(categoria=categoria) if categoria else qs


class MotoristaViewSet(_FiltroAtivoMixin, viewsets.ModelViewSet):
    queryset = Motorista.objects.all()
    serializer_class = MotoristaSerializer
    search_fields = ["nome", "cpf", "cnh", "telefone"]


class AtendenteViewSet(_FiltroAtivoMixin, viewsets.ModelViewSet):
    queryset = Atendente.objects.all()
    serializer_class = AtendenteSerializer
    search_fields = ["nome", "cpf", "telefone"]
