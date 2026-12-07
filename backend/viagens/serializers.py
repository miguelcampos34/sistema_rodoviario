from rest_framework import serializers

from .models import Passagem, Viagem


class ViagemSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    motorista_nome = serializers.CharField(source="motorista.nome", read_only=True)
    onibus_numero = serializers.CharField(source="onibus.numero", read_only=True)
    capacidade = serializers.IntegerField(read_only=True)
    assentos_ocupados = serializers.IntegerField(read_only=True)
    assentos_disponiveis = serializers.IntegerField(read_only=True)

    class Meta:
        model = Viagem
        fields = [
            "id", "tipo", "tipo_display", "rota", "origem", "destino", "distancia_km",
            "duracao_minutos", "motorista", "motorista_nome", "onibus", "onibus_numero",
            "preco_passagem", "partida", "chegada", "status", "status_display",
            "capacidade", "assentos_ocupados", "assentos_disponiveis",
        ]
        read_only_fields = ["status", "chegada"]


class PassagemSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    passageiro_nome = serializers.CharField(source="passageiro.nome", read_only=True)
    viagem_descricao = serializers.SerializerMethodField()

    class Meta:
        model = Passagem
        fields = [
            "id", "viagem", "viagem_descricao", "passageiro", "passageiro_nome", "assento",
            "preco_base", "valor_pago", "gratuita", "motivo_gratuidade", "status",
            "status_display", "criado_em", "cancelada_em",
        ]
        read_only_fields = fields

    def get_viagem_descricao(self, obj):
        return str(obj.viagem)


class VendaPassagemSerializer(serializers.Serializer):
    viagem = serializers.IntegerField(min_value=1, required=False)
    passageiro = serializers.IntegerField(min_value=1)
    assento = serializers.IntegerField(min_value=1, required=False, allow_null=True)
