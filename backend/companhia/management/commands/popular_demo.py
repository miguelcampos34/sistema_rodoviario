from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from common.fabricas import cpf_valido
from companhia.models import Companhia, Rota
from companhia.servicos import registrar_movimento
from companhia.models import MovimentoFinanceiro
from funcionarios.models import Atendente, Motorista
from onibus.models import Onibus
from passageiros.models import Passageiro
from viagens import servicos
from viagens.models import Viagem


class Command(BaseCommand):
    help = "Carrega dados de demonstração (somente se a base estiver vazia)."

    def handle(self, *args, **options):
        if Companhia.objects.exists():
            self.stdout.write("Base já possui dados; nada foi carregado.")
            return
        c = Companhia.objects.create(
            nome="Viação Planalto Express",
            quantidade_funcionarios=12,
            salario_base=Decimal("2800.00"),
            politica_salarial="Salário base + 5% por ano de casa; reajuste anual em março.",
        )
        registrar_movimento(c.pk, MovimentoFinanceiro.Tipo.AJUSTE_CREDITO, Decimal("250000.00"), "Verba inicial")
        r1 = Rota.objects.create(companhia=c, origem="Brasília - DF", destino="Goiânia - GO",
                                 distancia_km=Decimal("209.0"), duracao_minutos=210)
        r2 = Rota.objects.create(companhia=c, origem="Brasília - DF", destino="São Paulo - SP",
                                 distancia_km=Decimal("1015.0"), duracao_minutos=900)
        m1 = Motorista.objects.create(nome="Carlos Almeida", cpf=cpf_valido(111222333), telefone="61991112222",
                                      cnh="12345678901", categoria_cnh="D", salario=Decimal("4200.00"))
        m2 = Motorista.objects.create(nome="Roberto Nunes", cpf=cpf_valido(444555666), telefone="62992223333",
                                      cnh="10987654321", categoria_cnh="E", salario=Decimal("4800.00"))
        Atendente.objects.create(nome="Marina Souza", cpf=cpf_valido(777888999), telefone="6133334444",
                                 salario=Decimal("2300.00"))
        b1 = Onibus.objects.create(numero="INT-101", tipo=Onibus.Tipo.INTERESTADUAL, capacidade=44,
                                   preco_passagem=Decimal("289.90"))
        b2 = Onibus.objects.create(numero="ROD-201", tipo=Onibus.Tipo.RODOVIARIO, capacidade=40,
                                   preco_passagem=Decimal("79.90"))
        agora = timezone.now()
        v1 = Viagem.objects.create(tipo=Viagem.Tipo.INTERESTADUAL, rota=r2, motorista=m2, onibus=b1,
                                   partida=agora + timedelta(days=3))
        v2 = Viagem.objects.create(tipo=Viagem.Tipo.RODOVIARIA, rota=r1, motorista=m1, onibus=b2,
                                   partida=agora + timedelta(days=1))
        demo = [
            ("Ana Beatriz Lima", 111444777, 34, False),
            ("José Pereira", 222333444, 71, False),
            ("Pedro Henrique", 555666777, 4, False),
            ("Luciana Rocha", 888999000, 41, True),
        ]
        for nome, semente, idade, pcd in demo:
            p = Passageiro.objects.create(nome=nome, cpf=cpf_valido(semente), telefone="61980001111",
                                          idade=idade, pcd=pcd)
            servicos.vender_passagem(v1.pk, p.pk)
        self.stdout.write(self.style.SUCCESS("Dados de demonstração carregados."))
