from rest_framework import viewsets

from common.excecoes import EstadoInvalidoError
from common.regras import STATUS_VIAGEM_ATIVOS

from .models import Onibus
from .serializers import OnibusSerializer


class OnibusViewSet(viewsets.ModelViewSet):
    queryset = Onibus.objects.all()
    serializer_class = OnibusSerializer
    search_fields = ["numero"]

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("tipo"):
            qs = qs.filter(tipo=p["tipo"])
        if p.get("ativo") in ("true", "false"):
            qs = qs.filter(ativo=(p["ativo"] == "true"))
        if p.get("disponivel") == "true":
            qs = qs.filter(pk__in=[o.pk for o in qs if o.assentos_disponiveis > 0])
        return qs

    def perform_destroy(self, instance):
        if instance.viagens.filter(status__in=STATUS_VIAGEM_ATIVOS).exists():
            raise EstadoInvalidoError("O ônibus possui viagens agendadas ou em andamento.")
        instance.delete()
