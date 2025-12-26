from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_pcm, name="home"),
    path("dashboard/", views.dashboard_pcm, name="dashboard_pcm"),

    path("os/", views.lista_os, name="lista_os"),
    path("os/<int:os_id>/executar/", views.executar_os, name="executar_os"),
    path("os/<int:os_id>/reprogramar/", views.reprogramar_os, name="reprogramar_os"),

    path("gerar-preventivas/", views.gerar_preventivas_view, name="gerar_preventivas"),
    path("programacao/", views.programacao_semanal, name="programacao_semanal"),
    path("ativo/<int:ativo_id>/historico/", views.historico_ativo, name="historico_ativo"),
]
