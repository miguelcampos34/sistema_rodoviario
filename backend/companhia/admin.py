from django.contrib import admin

from .models import Companhia, MovimentoFinanceiro, Rota

admin.site.register(Companhia)
admin.site.register(Rota)
admin.site.register(MovimentoFinanceiro)
