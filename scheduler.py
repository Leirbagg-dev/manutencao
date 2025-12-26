from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore
from apscheduler.triggers.cron import CronTrigger
from django.conf import settings
from manutencao.services import congelar_plano_semanal
import logging

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler(timezone=settings.TIME_ZONE)


def start():
    scheduler.add_jobstore(DjangoJobStore(), "default")

    scheduler.add_job(
        congelar_plano_semanal,
        trigger=CronTrigger(
            day_of_week="wed",
            hour=20,
            minute=0,
            timezone=settings.TIME_ZONE,
        ),
        id="congelar_plano_semanal",
        max_instances=1,
        replace_existing=True,
    )

    scheduler.start()
    logger.info("Scheduler do Inspetec iniciado")