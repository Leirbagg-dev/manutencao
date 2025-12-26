import json
from datetime import date, timedelta, datetime
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Count

from ativos.models import Ativo
from manutencao.models import OrdemServico, Equipe
from manutencao.services import mtbf_mttr_mensal


# =========================================================
# DASHBOARD PRINCIPAL
# =========================================================
def dashboard_pcm(request):

    hoje = date.today()

    total_os_abertas = OrdemServico.objects.filter(status="ABERTA").count()

    total_os_encerradas = OrdemServico.objects.filter(
        status="ENC",
        data_fechamento__gte=hoje - timedelta(days=30)
    ).count()

    total_preventivas = OrdemServico.objects.filter(tipo="PREV").count()
    total_corretivas = OrdemServico.objects.filter(tipo="COR").count()

    # OS por equipe
    os_por_equipe = (
        OrdemServico.objects
        .filter(status="ABERTA")
        .values("equipe__nome")
        .annotate(total=Count("id"))
        .order_by("equipe__nome")
    )

    labelsEquipe = [o["equipe__nome"] or "Sem equipe" for o in os_por_equipe]
    dadosEquipe = [o["total"] for o in os_por_equipe]

    # Backlog
    backlog = (
        OrdemServico.objects
        .filter(status="ABERTA")
        .values("equipe__nome")
        .annotate(total=Count("id"))
        .order_by("equipe__nome")
    )

    labelsBacklog = [b["equipe__nome"] or "Sem equipe" for b in backlog]
    dadosBacklog = [b["total"] for b in backlog]

    # MTBF / MTTR
    meses, mtbf, mttr = mtbf_mttr_mensal()

    context = {
        "total_os_abertas": total_os_abertas,
        "total_os_encerradas": total_os_encerradas,
        "total_preventivas": total_preventivas,
        "total_corretivas": total_corretivas,

        "labelsEquipe": json.dumps(labelsEquipe),
        "dadosEquipe": json.dumps(dadosEquipe),

        "labelsBacklog": json.dumps(labelsBacklog),
        "dadosBacklog": json.dumps(dadosBacklog),

        "meses_json": json.dumps(meses),
        "mtbf_json": json.dumps(mtbf),
        "mttr_json": json.dumps(mttr),
    }

    return render(request, "manutencao/home.html", context)


# =========================================================
# LISTA DE ORDENS DE SERVIÇO
# =========================================================
def lista_os(request):
    os_list = OrdemServico.objects.select_related("ativo", "equipe").order_by("-data_programada")
    return render(request, "manutencao/lista_os.html", {"os_list": os_list})


# =========================================================
# EXECUTAR OS
# =========================================================
def executar_os(request, os_id):
    os = get_object_or_404(OrdemServico, id=os_id)
    os.status = "ENC"
    os.data_fechamento = date.today()
    os.save()
    return redirect("lista_os")


# =========================================================
# REPROGRAMAR OS
# =========================================================
def reprogramar_os(request, os_id):
    os = get_object_or_404(OrdemServico, id=os_id)

    if request.method == "POST":
        nova_data = request.POST.get("data_programada")

        if nova_data:
            os.data_programada = datetime.strptime(nova_data, "%Y-%m-%d").date()
            os.status = "PROGRAMADA"
            os.save()

        return redirect("lista_os")

    return render(request, "manutencao/reprogramar_os.html", {"os": os})


# =========================================================
# GERAR PREVENTIVAS
# =========================================================
def gerar_preventivas_view(request):
    return redirect("lista_os")


# =========================================================
# PROGRAMAÇÃO SEMANAL
# =========================================================
def programacao_semanal(request):

    hoje = date.today()
    limite = hoje + timedelta(days=21)

    os_programadas = OrdemServico.objects.filter(
        data_programada__isnull=False,
        data_programada__gte=hoje,
        data_programada__lte=limite,
        status__in=["ABERTA", "PROGRAMADA"]
    ).select_related("ativo", "equipe").order_by("data_programada")

    return render(request, "manutencao/programacao_semanal.html", {
        "os_programadas": os_programadas,
        "hoje": hoje,
        "limite": limite
    })


# =========================================================
# HISTÓRICO DO ATIVO
# =========================================================
def historico_ativo(request, ativo_id):
    ativo = get_object_or_404(Ativo, id=ativo_id)
    os_list = OrdemServico.objects.filter(ativo=ativo).order_by("-data_programada")

    return render(request, "manutencao/historico_ativo.html", {
        "ativo": ativo,
        "os_list": os_list
    })
