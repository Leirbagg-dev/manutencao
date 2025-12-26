from datetime import date, timedelta
from django.db.models import Sum, Avg
from django.db.models.functions import TruncMonth
from django.core.files.base import ContentFile
from django.utils.timezone import localdate

from .models import PlanoPreventivo, OrdemServico, PlanoSemanal


# ==========================
# CONFIGURAÇÃO
# ==========================
ANTECEDENCIA_PREVENTIVA = 21  # dias
HORAS_DIA = 7


# ==========================
# DATAS
# ==========================
def calcular_vencimento(plano):
    base = plano.ultima_execucao or date.today()

    if plano.frequencia == 'DIARIO':
        return base + timedelta(days=1)
    if plano.frequencia == 'SEMANAL':
        return base + timedelta(days=7)
    if plano.frequencia == 'MENSAL':
        return base + timedelta(days=30)
    if plano.frequencia == 'TRIMESTRAL':
        return base + timedelta(days=90)
    if plano.frequencia == 'ANUAL':
        return base + timedelta(days=365)

    return base


def deve_gerar_os(plano):
    hoje = date.today()

    # Nunca executou → gera
    if not plano.ultima_execucao:
        return True

    # REGRA ESPECIAL: DIÁRIO
    if plano.frequencia == 'DIARIO':
        return True

    vencimento = calcular_vencimento(plano)
    data_geracao = vencimento - timedelta(days=ANTECEDENCIA_PREVENTIVA)

    return hoje >= data_geracao


# ==========================
# GERAÇÃO DE OS PREVENTIVA
# ==========================
def gerar_os_preventivas():
    planos = PlanoPreventivo.objects.filter(ativo_plano=True)

    for plano in planos:
        if not deve_gerar_os(plano):
            continue

        vencimento = calcular_vencimento(plano)

        # 🔹 DIÁRIO → só impede duplicar no mesmo dia
        if plano.frequencia == 'DIARIO':
            existe = OrdemServico.objects.filter(
                plano_preventivo=plano,
                data_programada=vencimento
            ).exists()
        else:
            existe = OrdemServico.objects.filter(
                plano_preventivo=plano,
                status='ABERTA'
            ).exists()

        if not existe:
            criar_os(plano, vencimento)


def criar_os(plano, data_programada):
    procedimento = None

    if plano.procedimento:
        procedimento = ContentFile(
            plano.procedimento.read(),
            name=plano.procedimento.name.split('/')[-1]
        )

    OrdemServico.objects.create(
        plano_preventivo=plano,
        ativo=plano.ativo,
        tipo='PREV',
        status='ABERTA',
        descricao=plano.descricao,
        prioridade='MEDIA',
        equipe=plano.equipe,
        data_programada=data_programada,
        procedimento=procedimento
    )


# ==========================
# INDICADORES PCM
# ==========================
def calcular_mtbf(ativo):
    falhas = OrdemServico.objects.filter(
        ativo=ativo,
        tipo='COR',
        status='ENC'
    )

    qtd = falhas.count()
    if qtd == 0:
        return None

    tempo = falhas.aggregate(total=Sum('tempo_parada_horas'))['total'] or 0
    return round(tempo / qtd, 2)


def calcular_mttr(ativo):
    reparos = OrdemServico.objects.filter(
        ativo=ativo,
        tipo='COR',
        status='ENC'
    )

    qtd = reparos.count()
    if qtd == 0:
        return None

    tempo = reparos.aggregate(total=Sum('tempo_parada_horas'))['total'] or 0
    return round(tempo / qtd, 2)


def mtbf_mttr_mensal():
    dados = (
        OrdemServico.objects
        .filter(status='ENC', tempo_parada_horas__isnull=False)
        .annotate(mes=TruncMonth('data_fechamento'))
        .values('mes')
        .annotate(mttr=Avg('tempo_parada_horas'))
        .order_by('mes')
    )

    meses, mtbf, mttr = [], [], []

    for d in dados:
        meses.append(d['mes'].strftime('%m/%Y'))
        valor_mttr = round(d['mttr'], 2) if d['mttr'] else 0
        mttr.append(valor_mttr)
        mtbf.append(round(720 / valor_mttr, 2) if valor_mttr else 0)

    return meses, mtbf, mttr


# ==========================
# CONGELAMENTO DO PLANO SEMANAL (FOTO OFICIAL)
# ==========================
from datetime import timedelta
from django.utils.timezone import localdate

def congelar_plano_semanal():
    hoje = localdate()

    # Segunda da semana atual
    segunda_atual = hoje - timedelta(days=hoje.weekday())

    # Semana 1 = próxima semana
    inicio = segunda_atual + timedelta(days=7)
    fim = inicio + timedelta(days=6)

    os_semana = OrdemServico.objects.filter(
        status='ABERTA',
        data_programada__range=[inicio, fim]
    )

    dados = []

    for os in os_semana:
        dados.append({
            "id": os.id,
            "ativo": str(os.ativo),
            "equipe": os.equipe.nome if os.equipe else "",
            "data": os.data_programada.strftime("%Y-%m-%d"),
            "tipo": os.get_tipo_display(),
            "descricao": os.descricao,
            "procedimento": os.procedimento.url if os.procedimento else None
        })

    PlanoSemanal.objects.update_or_create(
        semana_inicio=inicio,
        defaults={"dados": dados}
    )
