from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class Perfil(models.Model):
    PLANOS = [(1, 'Suplementação personalizada'), (2, 'Acompanhamento especializado')]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    nome = models.CharField(max_length=120)
    cidade = models.CharField(max_length=120, blank=True)
    idade = models.PositiveIntegerField(null=True, blank=True)
    telefone = models.CharField(max_length=30, blank=True)
    cpf = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatares/', blank=True)
    bio = models.CharField(max_length=200, blank=True)
    plano = models.PositiveSmallIntegerField(choices=PLANOS, default=1)
    periodo_meses = models.PositiveSmallIntegerField(default=12)
    valor_mensal = models.DecimalField(max_digits=8, decimal_places=2, default=149)
    servicos_plano2 = models.JSONField(default=list, blank=True)
    forma_pagamento = models.CharField(max_length=20, default='cartao')
    assinatura_inicio = models.DateField(default=timezone.localdate)
    # endereço de entrega
    cep = models.CharField(max_length=12, blank=True)
    endereco = models.CharField(max_length=200, blank=True)
    numero = models.CharField(max_length=20, blank=True)
    complemento = models.CharField(max_length=100, blank=True)
    bairro = models.CharField(max_length=100, blank=True)
    cidade_entrega = models.CharField(max_length=100, blank=True)
    uf = models.CharField(max_length=2, blank=True)
    preferencias_kit = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return self.nome

    @property
    def primeiro_nome(self):
        return self.nome.split()[0] if self.nome else ''

    @property
    def iniciais(self):
        partes = self.nome.split()
        return (partes[0][0] + (partes[-1][0] if len(partes) > 1 else '')).upper() if partes else '?'

    @property
    def endereco_completo(self):
        if not self.endereco:
            return ''
        comp = f' — {self.complemento}' if self.complemento else ''
        return f'{self.endereco}, {self.numero}{comp} · {self.bairro} · {self.cidade_entrega}/{self.uf} · CEP {self.cep}'


class Avaliacao(models.Model):
    TIPOS = [('triagem', 'Triagem inicial'), ('reavaliacao', 'Reavaliação')]
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.CASCADE, related_name='avaliacoes')
    tipo = models.CharField(max_length=20, choices=TIPOS, default='triagem')
    respostas = models.JSONField(default=dict)
    plano_recomendado = models.PositiveSmallIntegerField(default=1)
    motivos = models.JSONField(default=list)
    necessidades = models.JSONField(default=list)
    alertas = models.JSONField(default=list)
    nivel_alerta = models.CharField(max_length=20, blank=True)  # '', 'orientacao', 'urgencia'
    indice_bem_estar = models.PositiveSmallIntegerField(default=50)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-criado_em']


class Produto(models.Model):
    nome = models.CharField(max_length=80)
    subtitulo = models.CharField(max_length=120)
    finalidade = models.TextField()
    beneficios = models.JSONField(default=list)
    dosagem = models.CharField(max_length=120)
    modo_uso = models.CharField(max_length=160)
    apresentacao = models.CharField(max_length=80)
    imagem = models.ImageField(upload_to='produtos/', blank=True)
    cor = models.CharField(max_length=20, default='#c9a96e')
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['ordem']

    def __str__(self):
        return self.nome


class Pedido(models.Model):
    STATUS = [
        ('confirmado', 'Pedido confirmado'),
        ('separacao', 'Em separação'),
        ('transporte', 'Em transporte'),
        ('entregue', 'Entregue'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pedidos')
    produtos = models.ManyToManyField(Produto)
    numero = models.CharField(max_length=20)
    ciclo = models.PositiveSmallIntegerField(default=1)
    endereco = models.CharField(max_length=300)
    data_entrega = models.DateField()
    janela = models.CharField(max_length=40, default='08h às 12h')
    status = models.CharField(max_length=20, choices=STATUS, default='confirmado')
    rastreio = models.CharField(max_length=30, blank=True)
    observacao = models.CharField(max_length=300, blank=True)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-criado_em']

    @property
    def etapa(self):
        return [s for s, _ in self.STATUS].index(self.status)


class Post(models.Model):
    TIPOS = [
        ('relato', 'Relato'),
        ('antes_depois', 'Antes & depois'),
        ('conquista', 'Conquista'),
        ('duvida', 'Dúvida'),
        ('dica', 'Dica'),
    ]
    autor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    tipo = models.CharField(max_length=20, choices=TIPOS, default='relato')
    texto = models.TextField()
    imagem = models.ImageField(upload_to='comunidade/', blank=True)
    imagem_antes = models.ImageField(upload_to='comunidade/', blank=True)
    imagem_depois = models.ImageField(upload_to='comunidade/', blank=True)
    legenda_antes = models.CharField(max_length=60, blank=True)
    legenda_depois = models.CharField(max_length=60, blank=True)
    curtidas = models.ManyToManyField(User, related_name='posts_curtidos', blank=True)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-criado_em']


class Comentario(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comentarios')
    autor = models.ForeignKey(User, on_delete=models.CASCADE)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='respostas')
    texto = models.TextField()
    curtidas = models.ManyToManyField(User, related_name='comentarios_curtidos', blank=True)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['criado_em']


class Conteudo(models.Model):
    CATEGORIAS = [
        ('menopausa', 'Menopausa'),
        ('climaterio', 'Climatério'),
        ('hormonal', 'Saúde hormonal'),
        ('suplementacao', 'Suplementação'),
        ('longevidade', 'Longevidade'),
    ]
    FORMATOS = [('artigo', 'Artigo'), ('video', 'Vídeo-aula'), ('guia', 'Guia prático'), ('podcast', 'Podcast')]
    titulo = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    formato = models.CharField(max_length=20, choices=FORMATOS, default='artigo')
    resumo = models.CharField(max_length=260)
    corpo = models.TextField()
    imagem = models.ImageField(upload_to='conteudos/', blank=True)
    duracao = models.CharField(max_length=20)
    autor = models.CharField(max_length=80)
    exclusivo_plano2 = models.BooleanField(default=False)
    destaque = models.BooleanField(default=False)

    def paragrafos(self):
        return [p.strip() for p in self.corpo.split('\n\n') if p.strip()]


class Feedback(models.Model):
    RESULTADOS = [('positivo', 'Positivo'), ('negativo', 'Precisa de ajustes')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='feedbacks')
    ciclo = models.PositiveSmallIntegerField(default=1)
    respostas = models.JSONField(default=dict)
    nota = models.PositiveSmallIntegerField(default=0)
    resultado = models.CharField(max_length=20, choices=RESULTADOS)
    resumo = models.TextField()
    ajustes = models.JSONField(default=list)
    encaminhar = models.BooleanField(default=False)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-criado_em']


class Profissional(models.Model):
    nome = models.CharField(max_length=120)
    especialidade = models.CharField(max_length=120)
    registro = models.CharField(max_length=40)
    bio = models.TextField()
    citacao = models.CharField(max_length=220, blank=True)
    foto = models.ImageField(upload_to='profissionais/', blank=True)
    embaixador = models.BooleanField(default=True)
    atende = models.BooleanField(default=True)
    valor_consulta = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    def __str__(self):
        return self.nome


class Consulta(models.Model):
    STATUS = [('agendada', 'Agendada'), ('realizada', 'Realizada'), ('cancelada', 'Cancelada')]
    MODALIDADES = [('video', 'Teleconsulta'), ('presencial', 'Presencial')]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='consultas')
    profissional = models.ForeignKey(Profissional, on_delete=models.CASCADE)
    data_hora = models.DateTimeField()
    modalidade = models.CharField(max_length=20, choices=MODALIDADES, default='video')
    motivo = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=STATUS, default='agendada')

    class Meta:
        ordering = ['data_hora']


class Registro(models.Model):
    TIPOS = [
        ('orientacao', 'Orientação'),
        ('exame', 'Solicitação de exames'),
        ('resultado', 'Resultado de exame'),
        ('plano', 'Plano de cuidado'),
        ('nota', 'Nota da consulta'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='registros')
    profissional = models.ForeignKey(Profissional, null=True, blank=True, on_delete=models.SET_NULL, related_name='registros_emitidos')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    titulo = models.CharField(max_length=160)
    texto = models.TextField()
    data = models.DateField(default=timezone.localdate)

    class Meta:
        ordering = ['-data']


class Depoimento(models.Model):
    nome = models.CharField(max_length=80)
    idade = models.PositiveSmallIntegerField()
    cidade = models.CharField(max_length=80)
    texto = models.TextField()
    foto = models.ImageField(upload_to='depoimentos/', blank=True)
    tempo = models.CharField(max_length=40)
