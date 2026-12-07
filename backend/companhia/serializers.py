from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from .models import Companhia, MovimentoFinanceiro, Rota
from .servicos import exigir_companhia, registrar_movimento

Tipo = MovimentoFinanceiro.Tipo


class CompanhiaSerializer(serializers.ModelSerializer):
    verba = serializers.DecimalField(
        max_digits=14, decimal_places=2, min_value=Decimal("0"), required=False
    )
    funcionarios_cadastrados = serializers.IntegerField(read_only=True)
    folha_mensal = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = Companhia
        fields = [
            "id", "nome", "quantidade_funcionarios", "verba", "salario_base",
            "politica_salarial", "funcionarios_cadastrados", "folha_mensal",
        ]

    @transaction.atomic
    def create(self, validated_data):
        verba = validated_data.pop("verba", Decimal("0"))
        instancia = super().create(validated_data)
        if verba > 0:
            registrar_movimento(instancia.pk, Tipo.AJUSTE_CREDITO, verba, "Verba inicial", "verba-inicial")
        instancia.refresh_from_db()
        return instancia

    @transaction.atomic
    def update(self, instance, validated_data):
        nova_verba = validated_data.pop("verba", None)
        instancia = super().update(instance, validated_data)
        if nova_verba is not None:
            instancia.refresh_from_db()
            delta = nova_verba - instancia.verba
            if delta > 0:
                registrar_movimento(instancia.pk, Tipo.AJUSTE_CREDITO, delta, "Ajuste manual de verba", "ajuste")
            elif delta < 0:
                registrar_movimento(instancia.pk, Tipo.AJUSTE_DEBITO, -delta, "Ajuste manual de verba", "ajuste")
            instancia.refresh_from_db()
        return instancia


class RotaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rota
        fields = ["id", "companhia", "origem", "destino", "distancia_km", "duracao_minutos", "ativa"]
        extra_kwargs = {"companhia": {"required": False}}

    def create(self, validated_data):
        if not validated_data.get("companhia"):
            validated_data["companhia"] = exigir_companhia()
        return super().create(validated_data)


class MovimentoFinanceiroSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source="get_tipo_display", read_only=True)
    sentido = serializers.CharField(read_only=True)

    class Meta:
        model = MovimentoFinanceiro
        fields = [
            "id", "tipo", "tipo_display", "sentido", "valor", "saldo_apos",
            "descricao", "referencia", "criado_em",
        ]
        read_only_fields = fields
