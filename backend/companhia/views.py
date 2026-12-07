from decimal import Decimal

from django.db.models import Sum
from rest_framework import mixins, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from common.excecoes import EstadoInvalidoError

from . import servicos
from .models import Companhia, MovimentoFinanceiro, Rota
from .serializers import CompanhiaSerializer, MovimentoFinanceiroSerializer, RotaSerializer


class CompanhiaViewSet(viewsets.ModelViewSet):
    queryset = Companhia.objects.all()
    serializer_class = CompanhiaSerializer
    search_fields = ["nome"]

    def perform_destroy(self, instance):
        if instance.movimentos.exists():
            raise EstadoInvalidoError("Companhia com movimentações financeiras não pode ser excluída.")
        instance.delete()

    @action(detail=True, methods=["get", "post"], url_path="folha")
    def folha(self, request, pk=None):
        """GET: resumo da folha. POST {competencia: 'AAAA-MM'}: paga a folha."""
        companhia = self.get_object()
        if request.method == "POST":
            movimento = servicos.pagar_folha(companhia, request.data.get("competencia", ""))
            return Response(MovimentoFinanceiroSerializer(movimento).data, status=201)
        return Response(
            {
                "funcionarios_ativos": companhia.funcionarios_cadastrados,
                "folha_mensal": companhia.folha_mensal,
                "verba": companhia.verba,
            }
        )


class RotaViewSet(viewsets.ModelViewSet):
    queryset = Rota.objects.all()
    serializer_class = RotaSerializer
    search_fields = ["origem", "destino"]

    def get_queryset(self):
        qs = super().get_queryset()
        ativa = self.request.query_params.get("ativa")
        if ativa in ("true", "false"):
            qs = qs.filter(ativa=(ativa == "true"))
        return qs


class MovimentoFinanceiroViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = MovimentoFinanceiro.objects.all()
    serializer_class = MovimentoFinanceiroSerializer
    search_fields = ["descricao", "referencia"]

    def get_queryset(self):
        qs = super().get_queryset()
        tipo = self.request.query_params.get("tipo")
        return qs.filter(tipo=tipo) if tipo else qs


@api_view(["GET"])
@permission_classes([AllowAny])
def saude(request):
    return Response({"status": "ok"})


@api_view(["GET"])
def dashboard(request):
    from funcionarios.models import CategoriaFuncionario, Funcionario
    from onibus.models import Onibus
    from passageiros.models import Passageiro
    from viagens.models import Passagem, Viagem

    companhia = Companhia.principal()
    contagem = {s: Viagem.objects.filter(status=s).count() for s in Viagem.Status.values}
    receita = Passagem.objects.filter(status=Passagem.Status.ATIVA).aggregate(t=Sum("valor_pago"))["t"]
    proximas = (
        Viagem.objects.filter(status=Viagem.Status.AGENDADA)
        .select_related("motorista", "onibus")
        .order_by("partida")[:6]
    )
    return Response(
        {
            "companhia": companhia.nome if companhia else None,
            "funcionarios": Funcionario.objects.count(),
            "motoristas": Funcionario.objects.filter(categoria=CategoriaFuncionario.MOTORISTA).count(),
            "atendentes": Funcionario.objects.filter(categoria=CategoriaFuncionario.ATENDENTE).count(),
            "passageiros": Passageiro.objects.count(),
            "onibus": Onibus.objects.count(),
            "onibus_ativos": Onibus.objects.filter(ativo=True).count(),
            "viagens_total": sum(contagem.values()),
            "viagens": contagem,
            "verba": companhia.verba if companhia else Decimal("0.00"),
            "folha_mensal": companhia.folha_mensal if companhia else Decimal("0.00"),
            "receita_passagens": receita or Decimal("0.00"),
            "proximas_viagens": [
                {
                    "id": v.id,
                    "origem": v.origem,
                    "destino": v.destino,
                    "partida": v.partida,
                    "motorista": v.motorista.nome,
                    "onibus": v.onibus.numero,
                    "assentos_disponiveis": v.assentos_disponiveis,
                }
                for v in proximas
            ],
        }
    )
