from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Passageiro
from .serializers import PassageiroSerializer


class PassageiroViewSet(viewsets.ModelViewSet):
    queryset = Passageiro.objects.all()
    serializer_class = PassageiroSerializer
    search_fields = ["nome", "cpf", "telefone"]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.query_params.get("pcd") == "true":
            qs = qs.filter(pcd=True)
        return qs

    @action(detail=True, methods=["get"])
    def historico(self, request, pk=None):
        """Histórico de passagens adquiridas pelo passageiro."""
        from viagens.serializers import PassagemSerializer

        passageiro = self.get_object()
        passagens = passageiro.passagens.select_related("viagem", "passageiro").order_by("-criado_em")
        return Response(PassagemSerializer(passagens, many=True).data)
