from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.core.exceptions import ValidationError

from manutencao.models import OrdemServico, MovimentacaoPlano
from manutencao.utils import obter_semana_plano


@receiver(pre_save, sender=OrdemServico)
def auditar_plano(sender, instance, **kwargs):

    if not instance.pk:
        return

    antigo = OrdemServico.objects.get(pk=instance.pk)

    campos = ['data_programada', 'equipe_id', 'ativo_id', 'tipo', 'status']

    for campo in campos:
        valor_antigo = getattr(antigo, campo)
        valor_novo = getattr(instance, campo)

        if valor_antigo != valor_novo:

            semana = obter_semana_plano(instance.data_programada)

            # 🧊 Somente semana 0 é bloqueada
            if semana == 0:
                raise ValidationError("Plano oficial congelado — alterações bloqueadas")

            # 📜 Semana 1 e 2 são apenas registradas
            if semana in [1, 2]:
                MovimentacaoPlano.objects.create(
                    os=instance,
                    campo=campo,
                    valor_anterior=str(valor_antigo),
                    valor_novo=str(valor_novo),
                    semana_plano=semana
                )
