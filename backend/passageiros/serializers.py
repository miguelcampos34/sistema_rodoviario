from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from common.serializers import CampoCPF, CampoTelefone

from .models import Passageiro


class PassageiroSerializer(serializers.ModelSerializer):
    cpf = CampoCPF(
        validators=[UniqueValidator(queryset=Passageiro.objects.all(), message="Já existe um passageiro com este CPF.")]
    )
    telefone = CampoTelefone()
    gratuito = serializers.BooleanField(read_only=True)
    motivo_gratuidade = serializers.CharField(read_only=True)

    class Meta:
        model = Passageiro
        fields = ["id", "nome", "cpf", "telefone", "idade", "pcd", "gratuito", "motivo_gratuidade"]
