from django.core.management.base import BaseCommand
from manutencao.scheduler import start

class Command(BaseCommand):
    help = "Inicia o APScheduler do Inspetec"

    def handle(self, *args, **options):
        start()
        self.stdout.write(self.style.SUCCESS("Scheduler do Inspetec iniciado com sucesso"))