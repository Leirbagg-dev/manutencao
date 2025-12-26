from django.contrib import admin
from .models import OrdemServico

@admin.register(OrdemServico)
class OrdemServicoAdmin(admin.ModelAdmin):
    list_display = ('id', 'ativo', 'tipo', 'status','equipe', 'data_abertura' )
    list_filter = ('tipo', 'status','equipe')
    search_fields = ('descricao',)
    exclude = ('data_fechamento',)

from .models import PlanoPreventivo

@admin.register(PlanoPreventivo)
class PlanoPreventivoAdmin(admin.ModelAdmin):
    list_display = ('ativo', 'frequencia', 'ultima_execucao', 'equipe', 'ativo_plano')
    list_filter = ('frequencia', 'ativo_plano','equipe')

from .models import Equipe

@admin.register(Equipe)
class EquipeAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ativa', 'capacidade_diaria')
    list_filter = ('ativa',)
    search_fields = ('nome',)

# Register your models here.
