from django import forms
from manutencao.models import OrdemServico


class OrdemServicoForm(forms.ModelForm):
    class Meta:
        model = OrdemServico
        fields = [
            'ativo',
            'tipo',
            'descricao',
            'equipe',
            'tempo_parada_horas',
            'data_programada',
            'prioridade'
        ]

        widgets = {
            'data_programada': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'descricao': forms.Textarea(
                attrs={'rows': 3, 'class': 'form-control'}
            ),
        }
