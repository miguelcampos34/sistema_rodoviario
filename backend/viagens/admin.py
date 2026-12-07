from django.contrib import admin

from .models import Passagem, Viagem

admin.site.register(Viagem)
admin.site.register(Passagem)
