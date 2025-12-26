from django.core.management.base import BaseCommand
from manutencao.services import gerar_os_preventivas


class Command(BaseCommand):
    help = 'Gera Ordens de Serviço Preventivas automaticamente'

    def handle(self, *args, **kwargs):
        gerar_os_preventivas()
        self.stdout.write(self.style.SUCCESS('OS preventivas geradas com sucesso'))
