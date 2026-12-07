from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from common.excecoes import EstadoInvalidoError

from . import servicos
from .models import Passagem, Viagem
from .serializers import PassagemSerializer, VendaPassagemSerializer, ViagemSerializer


class ViagemViewSet(viewsets.ModelViewSet):
    queryset = Viagem.objects.select_related("motorista", "onibus", "rota")
    serializer_class = ViagemSerializer
    search_fields = ["origem", "destino", "motorista__nome", "onibus__numero"]

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        if p.get("tipo"):
            qs = qs.filter(tipo=p["tipo"])
        return qs

    def update(self, request, *args, **kwargs):
        if self.get_object().status != Viagem.Status.AGENDADA:
            raise EstadoInvalidoError("Somente viagens agendadas podem ser editadas.")
        return super().update(request, *args, **kwargs)

    def perform_destroy(self, instance):
        if instance.status in (Viagem.Status.EM_ANDAMENTO, Viagem.Status.CONCLUIDA):
            raise EstadoInvalidoError("Viagens em andamento ou concluídas não podem ser excluídas.")
        if instance.passagens.exists():
            raise EstadoInvalidoError(
                "A viagem possui passagens registradas. Cancele a viagem em vez de excluí-la."
            )
        instance.delete()

    def _acao(self, funcao):
        viagem = self.get_object()
        return Response(ViagemSerializer(funcao(viagem.pk)).data)

    @action(detail=True, methods=["post"])
    def iniciar(self, request, pk=None):
        return self._acao(servicos.iniciar_viagem)

    @action(detail=True, methods=["post"])
    def concluir(self, request, pk=None):
        return self._acao(servicos.concluir_viagem)

    @action(detail=True, methods=["post"])
    def cancelar(self, request, pk=None):
        return self._acao(servicos.cancelar_viagem)

    @action(detail=True, methods=["get"])
    def passagens(self, request, pk=None):
        viagem = self.get_object()
        qs = viagem.passagens.select_related("viagem", "passageiro").order_by("assento")
        return Response(PassagemSerializer(qs, many=True).data)

    @action(detail=True, methods=["post"], url_path="vender-passagem")
    def vender_passagem(self, request, pk=None):
        viagem = self.get_object()
        dados = VendaPassagemSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        passagem = servicos.vender_passagem(
            viagem.pk, dados.validated_data["passageiro"], dados.validated_data.get("assento")
        )
        return Response(PassagemSerializer(passagem).data, status=201)


class PassagemViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Passagem.objects.select_related("viagem", "passageiro")
    serializer_class = PassagemSerializer
    search_fields = ["passageiro__nome", "passageiro__cpf", "viagem__origem", "viagem__destino"]

    def get_queryset(self):
        qs = super().get_queryset()
        p = self.request.query_params
        for campo in ("status", "viagem", "passageiro"):
            if p.get(campo):
                qs = qs.filter(**{campo: p[campo]})
        return qs

    def create(self, request, *args, **kwargs):
        dados = VendaPassagemSerializer(data=request.data)
        dados.is_valid(raise_exception=True)
        if not dados.validated_data.get("viagem"):
            raise ValidationError({"viagem": ["Informe a viagem."]})
        passagem = servicos.vender_passagem(
            dados.validated_data["viagem"],
            dados.validated_data["passageiro"],
            dados.validated_data.get("assento"),
        )
        return Response(PassagemSerializer(passagem).data, status=201)

    @action(detail=True, methods=["post"])
    def cancelar(self, request, pk=None):
        passagem = self.get_object()
        return Response(PassagemSerializer(servicos.cancelar_passagem(passagem.pk)).data)
