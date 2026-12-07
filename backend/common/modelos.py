from django.db import models


class ModeloBase(models.Model):
    """Base abstrata: datas de auditoria e validação completa a cada save().

    Chamar full_clean() no save garante que as regras do modelo valham também
    quando o objeto é criado fora da API (admin, shell, scripts, testes).
    """

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def _campos_fora_da_validacao(self):
        return [
            f.name
            for f in self._meta.concrete_fields
            if f.auto_created or (f.primary_key and f.is_relation)
        ]

    def save(self, *args, **kwargs):
        self.full_clean(exclude=self._campos_fora_da_validacao())
        super().save(*args, **kwargs)
