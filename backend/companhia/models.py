from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from common.modelos import ModeloBase
from common.validadores import validar_nao_negativo


class Companhia(ModeloBase):
    nome = models.CharField(max_length=120, unique=True)
    quantidade_funcionarios = models.PositiveIntegerField(
        default=0, help_text="Quadro de funcionários previsto/informado."
    )
    verba = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("0.00"), validators=[validar_nao_negativo]
    )
    salario_base = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00"), validators=[validar_nao_negativo]
    )
    politica_salarial = models.TextField(blank=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "companhia"

    def __str__(self):
        return self.nome

    @classmethod
    def principal(cls):
        """O sistema opera sobre a primeira companhia cadastrada."""
        return cls.objects.order_by("id").first()

    @property
    def funcionarios_cadastrados(self):
        from funcionarios.models import Funcionario

        return Funcionario.objects.count()

    @property
    def folha_mensal(self):
        from funcionarios.models import Funcionario

        total = Funcionario.objects.filter(ativo=True).aggregate(t=models.Sum("salario"))["t"]
        return total or Decimal("0.00")

    def clean(self):
        self.nome = (self.nome or "").strip()
        if not self.nome:
            raise ValidationError({"nome": "Informe o nome da companhia."})


class Rota(ModeloBase):
    companhia = models.ForeignKey(Companhia, on_delete=models.CASCADE, related_name="rotas")
    origem = models.CharField(max_length=80)
    destino = models.CharField(max_length=80)
    distancia_km = models.DecimalField(
        max_digits=8, decimal_places=1, validators=[validar_nao_negativo]
    )
    duracao_minutos = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    ativa = models.BooleanField(default=True)

    class Meta:
        ordering = ["origem", "destino"]

    def __str__(self):
        return f"{self.origem} → {self.destino}"

    def clean(self):
        self.origem = (self.origem or "").strip()
        self.destino = (self.destino or "").strip()
        if self.origem and self.destino:
            if self.origem.lower() == self.destino.lower():
                raise ValidationError({"destino": "Origem e destino devem ser diferentes."})
            if self.companhia_id:
                duplicada = (
                    Rota.objects.filter(
                        companhia_id=self.companhia_id,
                        origem__iexact=self.origem,
                        destino__iexact=self.destino,
                    )
                    .exclude(pk=self.pk)
                    .exists()
                )
                if duplicada:
                    raise ValidationError({"destino": "Já existe uma rota com esta origem e destino."})


class MovimentoFinanceiro(ModeloBase):
    """Livro-razão: a verba da companhia é sempre a soma dos movimentos."""

    class Tipo(models.TextChoices):
        RECEITA_PASSAGEM = "RECEITA_PASSAGEM", "Receita de passagem"
        ESTORNO_PASSAGEM = "ESTORNO_PASSAGEM", "Estorno de passagem"
        FOLHA = "FOLHA", "Pagamento de folha"
        AJUSTE_CREDITO = "AJUSTE_CREDITO", "Ajuste (crédito)"
        AJUSTE_DEBITO = "AJUSTE_DEBITO", "Ajuste (débito)"

    CREDITOS = ("RECEITA_PASSAGEM", "AJUSTE_CREDITO")
    DEBITOS = ("ESTORNO_PASSAGEM", "FOLHA", "AJUSTE_DEBITO")

    companhia = models.ForeignKey(Companhia, on_delete=models.CASCADE, related_name="movimentos")
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    valor = models.DecimalField(
        max_digits=14, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    saldo_apos = models.DecimalField(max_digits=14, decimal_places=2, validators=[validar_nao_negativo])
    descricao = models.CharField(max_length=200, blank=True)
    referencia = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["-criado_em", "-id"]

    def __str__(self):
        return f"{self.get_tipo_display()} {self.valor}"

    @property
    def sentido(self):
        return "ENTRADA" if self.tipo in self.CREDITOS else "SAIDA"
