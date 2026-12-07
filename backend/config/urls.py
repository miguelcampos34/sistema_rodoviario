"""Rotas principais da API REST."""
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from companhia.views import (
    CompanhiaViewSet,
    MovimentoFinanceiroViewSet,
    RotaViewSet,
    dashboard,
    saude,
)
from funcionarios.views import AtendenteViewSet, FuncionarioViewSet, MotoristaViewSet
from onibus.views import OnibusViewSet
from passageiros.views import PassageiroViewSet
from viagens.views import PassagemViewSet, ViagemViewSet

router = DefaultRouter()
router.register("companhias", CompanhiaViewSet, basename="companhia")
router.register("rotas", RotaViewSet, basename="rota")
router.register("movimentos", MovimentoFinanceiroViewSet, basename="movimento")
router.register("passageiros", PassageiroViewSet, basename="passageiro")
router.register("funcionarios", FuncionarioViewSet, basename="funcionario")
router.register("motoristas", MotoristaViewSet, basename="motorista")
router.register("atendentes", AtendenteViewSet, basename="atendente")
router.register("onibus", OnibusViewSet, basename="onibus")
router.register("viagens", ViagemViewSet, basename="viagem")
router.register("passagens", PassagemViewSet, basename="passagem")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/saude/", saude, name="saude"),
    path("api/dashboard/", dashboard, name="dashboard"),
    path("api/", include(router.urls)),
]
