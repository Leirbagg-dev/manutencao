from django.db import models
from django.contrib.auth.models import User
from ativos.models import Ativo


# =========================
# EQUIPE
# =========================
class Equipe(models.Model):
    nome = models.CharField(max_length=100)
    ativa = models.BooleanField(default=True)
    capacidade_diaria = models.PositiveIntegerField(
        default=5,
        help_text="Quantidade máxima de OS que a equipe executa por dia"
    )

    def __str__(self):
        return self.nome


# =========================
# PLANO PREVENTIVO
# =========================
class PlanoPreventivo(models.Model):

    FREQUENCIA_CHOICES = [
        ('DIARIO', 'Diário'),
        ('SEMANAL', 'Semanal'),
        ('MENSAL', 'Mensal'),
        ('TRIMESTRAL', 'Trimestral'),
        ('ANUAL', 'Anual'),
    ]

    ativo = models.ForeignKey(Ativo, on_delete=models.CASCADE)
    descricao = models.TextField()
    frequencia = models.CharField(max_length=15, choices=FREQUENCIA_CHOICES)
    ultima_execucao = models.DateField(null=True, blank=True)
    ativo_plano = models.BooleanField(default=True)

    equipe = models.ForeignKey(
        'Equipe',
        on_delete=models.PROTECT,
        related_name='planos_preventivos'
    )

    procedimento = models.FileField(
        upload_to='procedimentos_preventiva/',
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Preventiva - {self.ativo.codigo}"


# =========================
# ORDEM DE SERVIÇO
# =========================
class OrdemServico(models.Model):

    PRIORIDADE_CHOICES = [
        ('ALTA', 'Alta'),
        ('MEDIA', 'Média'),
        ('BAIXA', 'Baixa'),
    ]

    TIPO_CHOICES = [
        ('COR', 'Corretiva'),
        ('PREV', 'Preventiva'),
        ('PRED', 'Preditiva'),
    ]

    STATUS_CHOICES = [
        ('ABERTA', 'Aberta'),
        ('EXEC', 'Em execução'),
        ('ENC', 'Encerrada'),
    ]

    plano_preventivo = models.ForeignKey(
        PlanoPreventivo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ordens'
    )

    ativo = models.ForeignKey(Ativo, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=4, choices=TIPO_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='ABERTA')

    prioridade = models.CharField(max_length=5, choices=PRIORIDADE_CHOICES, default='MEDIA')
    descricao = models.TextField()

    equipe = models.ForeignKey(
        Equipe,
        on_delete=models.PROTECT,
        related_name='ordens'
    )

    data_abertura = models.DateTimeField(auto_now_add=True)
    data_fechamento = models.DateTimeField(null=True, blank=True)

    data_programada = models.DateField(null=True, blank=True, verbose_name="Data Programada")

    tempo_parada_horas = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    custo_manutencao = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    procedimento = models.FileField(upload_to='procedimentos_os/', null=True, blank=True)

    def __str__(self):
        return f"OS {self.id} - {self.ativo.codigo}"


# =========================
# PLANO SEMANAL CONGELADO
# =========================
class PlanoSemanal(models.Model):
    semana_inicio = models.DateField(unique=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    dados = models.JSONField()

    def __str__(self):
        return f"Plano oficial — semana de {self.semana_inicio}"


# =========================
# MOVIMENTAÇÃO DO PLANO
# =========================
class MovimentacaoPlano(models.Model):
    os = models.ForeignKey(OrdemServico, on_delete=models.CASCADE)
    usuario = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)

    campo = models.CharField(max_length=100)
    valor_anterior = models.TextField(null=True, blank=True)
    valor_novo = models.TextField(null=True, blank=True)

    data = models.DateTimeField(auto_now_add=True)
    semana_plano = models.PositiveSmallIntegerField()

    def __str__(self):
        return f"OS {self.os.id} | Semana {self.semana_plano} | {self.campo}"
