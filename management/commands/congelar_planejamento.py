from django.core.management.base import BaseCommand
from manutencao.models import OrdemServico, PlanoSemanal
from datetime import date, timedelta

class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        hoje = date.today()

        # Próxima segunda
        inicio_semana = hoje - timedelta(days=hoje.weekday()) + timedelta(days=7)
        fim_semana = inicio_semana + timedelta(days=6)

        # Se já existe plano, não faz nada
        if PlanoSemanal.objects.filter(semana_inicio=inicio_semana).exists():
            self.stdout.write("Plano já existe. Nada feito.")
            return

        ordens = OrdemServico.objects.filter(
            status="ABERTA",
            data_programada__range=(inicio_semana, fim_semana)
        )

        dados = []
        for os in ordens:
            dados.append({
                "id": os.id,
                "ativo": str(os.ativo),
                "data": os.data_programada.isoformat(),
                "equipe": os.equipe.nome if os.equipe else None,
                "tipo": os.get_tipo_display(),
            })

        PlanoSemanal.objects.create(
            semana_inicio=inicio_semana,
            dados=dados
        )

        self.stdout.write("Plano oficial criado com sucesso.")
