from datetime import date, timedelta
from manutencao.models import PlanoSemanal


def obter_semana_plano(data):
    """
    Retorna:
    0 → semana congelada
    1 → próxima semana
    2 → semana seguinte
    3 → terceira semana
    """
    plano = PlanoSemanal.objects.order_by('-criado_em').first()

    if not plano:
        return None

    inicio = plano.semana_inicio

    if data < inicio:
        return None

    delta = (data - inicio).days
    return delta // 7
