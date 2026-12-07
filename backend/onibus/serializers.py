from rest_framework import serializers

from .models import Onibus


class OnibusSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)
    assentos_disponiveis = serializers.IntegerField(read_only=True)
    preco_fixo = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = Onibus
        fields = [
            "id", "numero", "tipo", "tipo_display", "capacidade", "assentos_ocupados",
            "assentos_disponiveis", "preco_passagem", "preco_fixo", "ativo",
        ]
