from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from common.serializers import CampoCNH, CampoCPF, CampoTelefone

from .models import Atendente, Funcionario, Motorista

MSG_CPF = "Já existe um funcionário cadastrado com este CPF."


class FuncionarioSerializer(serializers.ModelSerializer):
    categoria_display = serializers.CharField(source="get_categoria_display", read_only=True)

    class Meta:
        model = Funcionario
        fields = ["id", "nome", "cpf", "telefone", "cargo", "categoria", "categoria_display", "salario", "ativo"]
        read_only_fields = fields


class MotoristaSerializer(serializers.ModelSerializer):
    cpf = CampoCPF(validators=[UniqueValidator(queryset=Funcionario.objects.all(), message=MSG_CPF)])
    telefone = CampoTelefone()
    cnh = CampoCNH(validators=[UniqueValidator(queryset=Motorista.objects.all(), message="CNH já cadastrada.")])

    class Meta:
        model = Motorista
        fields = ["id", "nome", "cpf", "telefone", "cnh", "categoria_cnh", "cargo", "salario", "ativo", "categoria"]
        read_only_fields = ["categoria"]


class AtendenteSerializer(serializers.ModelSerializer):
    cpf = CampoCPF(validators=[UniqueValidator(queryset=Funcionario.objects.all(), message=MSG_CPF)])
    telefone = CampoTelefone()

    class Meta:
        model = Atendente
        fields = ["id", "nome", "cpf", "telefone", "cargo", "salario", "ativo", "categoria"]
        read_only_fields = ["categoria"]
