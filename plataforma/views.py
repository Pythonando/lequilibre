import random
from datetime import datetime, time, timedelta

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_POST

from . import logica
from .models import (Avaliacao, Comentario, Consulta, Conteudo, Depoimento, Feedback, Pedido, Perfil, Post,
                     Produto, Profissional, Registro)


# ------------------------------------------------------------- utilidades ---

def _carregando(request, titulo, etapas, proximo, subtitulo=''):
    return render(request, 'publico/carregando.html', {
        'titulo': titulo, 'subtitulo': subtitulo, 'etapas': etapas, 'proximo': proximo,
    })


def _avaliacao_da_sessao(request):
    av_id = request.session.get('avaliacao_id')
    return Avaliacao.objects.filter(id=av_id).first() if av_id else None


def _perfil(request):
    perfil, _ = Perfil.objects.get_or_create(user=request.user, defaults={'nome': request.user.get_full_name() or request.user.username})
    return perfil


# ---------------------------------------------------------------- público ---

def home(request):
    return render(request, 'publico/home.html', {
        'medicos': Profissional.objects.filter(embaixador=True)[:4],
        'depoimentos': Depoimento.objects.all()[:6],
        'produtos': Produto.objects.all(),
        'membros': Perfil.objects.exclude(avatar='')[:6],
        'total_membros': 2847 + Perfil.objects.count(),
    })


def beneficios(request):
    return render(request, 'publico/beneficios.html', {
        'produtos': Produto.objects.all(),
        'conteudos': Conteudo.objects.all()[:3],
        'posts': Post.objects.exclude(imagem='').select_related('autor__perfil')[:3],
    })


def avaliacao(request):
    reavaliacao = request.user.is_authenticated and request.GET.get('reavaliacao') == '1'
    if request.method == 'POST':
        respostas = {}
        for pid, p in logica.PERGUNTAS.items():
            if p['tipo'] == 'multi':
                respostas[pid] = request.POST.getlist(pid)
            elif p['tipo'] == 'matriz':
                respostas[pid] = {k: request.POST.get(f'{pid}_{k}', '') for k, _ in p['linhas']}
            else:
                respostas[pid] = request.POST.get(pid, '').strip()
        r = logica.analisar_triagem(respostas)
        av = Avaliacao.objects.create(
            user=request.user if request.user.is_authenticated else None,
            tipo='reavaliacao' if request.POST.get('reavaliacao') == '1' else 'triagem',
            respostas=respostas, plano_recomendado=r['plano_recomendado'], motivos=r['motivos'],
            necessidades=r['necessidades'], alertas=r['alertas'], nivel_alerta=r['nivel_alerta'],
            indice_bem_estar=r['indice_bem_estar'],
        )
        request.session['avaliacao_id'] = av.id
        destino = reverse('evolucao') if av.tipo == 'reavaliacao' else reverse('resultado')
        return _carregando(request, 'Analisando sua avaliação', [
            'Organizando suas respostas',
            'Identificando sintomas e necessidades relatadas',
            'Cruzando com seu histórico de saúde',
            'Verificando sinais de alerta',
            'Selecionando o plano mais adequado ao seu perfil',
        ], destino, 'Nossa inteligência artificial especializada em saúde feminina está analisando seu perfil.')
    return render(request, 'publico/avaliacao.html', {'etapas': logica.ETAPAS, 'reavaliacao': reavaliacao})


def resultado(request):
    av = _avaliacao_da_sessao(request)
    if request.GET.get('id'):
        av = Avaliacao.objects.filter(pk=request.GET['id']).first() or av
    elif not av and request.user.is_authenticated:
        av = Avaliacao.objects.filter(user=request.user).first()
    if not av:
        return redirect('avaliacao')
    return render(request, 'publico/resultado.html', {'av': av, 'produtos': Produto.objects.all(),
                                                      'nome_plano': dict(Perfil.PLANOS)[av.plano_recomendado]})


def planos(request):
    av = _avaliacao_da_sessao(request)
    return render(request, 'publico/planos.html', {
        'av': av, 'periodos': logica.PERIODOS_PLANO1, 'servicos': logica.SERVICOS_PLANO2,
        'base2': logica.BASE_PLANO2, 'produtos': Produto.objects.all(),
    })


def _resumo_checkout(params):
    plano = int(params.get('plano', 1))
    if plano == 2:
        ids = params.getlist('servicos') if hasattr(params, 'getlist') else params.get('servicos', [])
        total, escolhidos = logica.valor_plano2(ids)
        return {'plano': 2, 'nome': 'Acompanhamento especializado', 'valor': total, 'meses': 12,
                'periodo_nome': 'Mensal, renovação automática', 'servicos': escolhidos, 'servicos_ids': ids,
                'base': logica.BASE_PLANO2}
    p = logica.valor_plano1(params.get('periodo', 12))
    return {'plano': 1, 'nome': 'Suplementação personalizada', 'valor': p['valor'], 'meses': p['meses'],
            'periodo_nome': p['nome'], 'total': p['valor'] * p['meses']}


def pagamento(request):
    if request.method == 'POST':
        resumo = _resumo_checkout(request.POST)
        request.session['checkout'] = {
            'plano': resumo['plano'], 'meses': resumo['meses'], 'valor': str(resumo['valor']),
            'servicos': resumo.get('servicos_ids', []), 'forma': request.POST.get('forma', 'cartao'),
        }
        return _carregando(request, 'Confirmando seu pagamento', [
            'Conectando com a operadora', 'Validando os dados', 'Ativando sua assinatura',
        ], reverse('cadastro'), 'Ambiente seguro · ambiente de demonstração, nenhuma cobrança é feita.')
    resumo = _resumo_checkout(request.GET)
    return render(request, 'publico/pagamento.html', {'r': resumo, 'produtos': Produto.objects.all(),
                                                      'periodos': logica.PERIODOS_PLANO1})


def cadastro(request):
    checkout = request.session.get('checkout')
    if not checkout:
        return redirect('planos')
    av = _avaliacao_da_sessao(request)
    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip() or 'Nova integrante'
        email = request.POST.get('email', '').strip().lower() or f'{slugify(nome)}@demo.com'
        base = slugify(nome.split()[0]) or 'membro'
        username = base
        while User.objects.filter(username=username).exists():
            username = f'{base}{random.randint(10, 999)}'
        user = User.objects.create_user(username=username, email=email,
                                        password=request.POST.get('senha') or 'demo1234',
                                        first_name=nome.split()[0])
        idade = None
        if av and av.respostas.get('idade'):
            idade = int(av.respostas['idade'][:2])
        perfil = Perfil.objects.create(
            user=user, nome=nome, telefone=request.POST.get('telefone', ''), cpf=request.POST.get('cpf', ''),
            cidade=(av.respostas.get('cidade') if av else '') or '', idade=idade,
            plano=checkout['plano'], periodo_meses=checkout['meses'], valor_mensal=checkout['valor'],
            servicos_plano2=checkout['servicos'], forma_pagamento=checkout['forma'],
        )
        if request.FILES.get('avatar'):
            perfil.avatar = request.FILES['avatar']; perfil.save()
        if av:
            av.user = user; av.save()
        login(request, user)
        del request.session['checkout']
        messages.success(request, f'Bem-vinda à L’Équilibre, {perfil.primeiro_nome}! Sua assinatura está ativa.')
        return redirect('painel')
    return render(request, 'publico/cadastro.html', {'checkout': checkout, 'av': av,
                                                     'nome_plano': dict(Perfil.PLANOS)[checkout['plano']]})


def entrar(request):
    if request.method == 'POST':
        user = User.objects.filter(username=request.POST.get('username')).first()
        if user:
            login(request, user)
            return redirect('painel')
    membros = Perfil.objects.select_related('user').filter(user__username__in=['mariana', 'claudia']).order_by('plano')
    return render(request, 'publico/entrar.html', {'membros': membros})


def sair(request):
    logout(request)
    return redirect('home')


def trocar_usuario(request, username):
    user = get_object_or_404(User, username=username)
    login(request, user)
    return redirect(request.GET.get('next') or 'painel')


# ---------------------------------------------------------------- área app ---

@login_required
def painel(request):
    perfil = _perfil(request)
    pedido = Pedido.objects.filter(user=request.user).first()
    return render(request, 'app/painel.html', {
        'perfil': perfil,
        'produtos': Produto.objects.all(),
        'pedido': pedido,
        'feedback': Feedback.objects.filter(user=request.user).first(),
        'avaliacao': Avaliacao.objects.filter(user=request.user).first(),
        'posts': Post.objects.select_related('autor__perfil').annotate(n_curtidas=Count('curtidas', distinct=True), n_coment=Count('comentarios', distinct=True))[:3],
        'conteudos': Conteudo.objects.filter(destaque=True)[:3],
        'consultas': Consulta.objects.filter(user=request.user, status='agendada', data_hora__gte=timezone.now()).select_related('profissional')[:2],
        'registros': Registro.objects.filter(user=request.user)[:2],
        'secao': 'painel',
    })


@login_required
def kit(request):
    perfil = _perfil(request)
    pedidos = Pedido.objects.filter(user=request.user).prefetch_related('produtos')
    return render(request, 'app/kit.html', {
        'perfil': perfil, 'produtos': Produto.objects.all(), 'pedidos': pedidos,
        'avaliacao': Avaliacao.objects.filter(user=request.user).first(),
        'feedback': Feedback.objects.filter(user=request.user).first(),
        'secao': 'kit',
    })


@login_required
def kit_personalizar(request):
    perfil = _perfil(request)
    if request.method == 'POST':
        perfil.preferencias_kit = {
            'horario': request.POST.get('horario', ''),
            'formato': request.POST.get('formato', ''),
            'restricoes': request.POST.getlist('restricoes'),
            'objetivo': request.POST.get('objetivo', ''),
            'obs': request.POST.get('obs', ''),
            'atualizado': timezone.localdate().strftime('%d/%m/%Y'),
        }
        perfil.save()
        messages.success(request, 'Seu kit foi reanalisado. A composição foi mantida e suas preferências de uso foram aplicadas.')
        return _carregando(request, 'Reanalisando seu kit', [
            'Lendo suas novas preferências', 'Comparando com sua avaliação', 'Verificando critérios de segurança',
            'Ajustando sua rotina de uso',
        ], reverse('kit'))
    return render(request, 'app/kit_personalizar.html', {'perfil': perfil, 'produtos': Produto.objects.all(), 'secao': 'kit'})


@login_required
def kit_entrega(request):
    perfil = _perfil(request)
    datas = logica.datas_entrega()
    if request.method == 'POST':
        for campo in ['cep', 'endereco', 'numero', 'complemento', 'bairro', 'cidade_entrega', 'uf']:
            setattr(perfil, campo, request.POST.get(campo, '').strip())
        perfil.uf = perfil.uf.upper()[:2]
        perfil.save()
        data = datetime.strptime(request.POST.get('data'), '%Y-%m-%d').date() if request.POST.get('data') else datas[0]
        ciclo = Pedido.objects.filter(user=request.user).count() + 1
        pedido = Pedido.objects.create(
            user=request.user, numero=f'LEQ-{random.randint(10000, 99999)}', ciclo=ciclo,
            endereco=perfil.endereco_completo, data_entrega=data, janela=request.POST.get('janela', '08h às 12h'),
            rastreio=f'BR{random.randint(100000000, 999999999)}LQ',
        )
        pedido.produtos.set(Produto.objects.all())
        messages.success(request, 'Pedido confirmado! Você receberá atualizações da entrega por aqui e por e-mail.')
        return redirect('pedido', pk=pedido.pk)
    return render(request, 'app/kit_entrega.html', {'perfil': perfil, 'datas': datas,
                                                    'produtos': Produto.objects.all(), 'secao': 'kit'})


@login_required
def pedido(request, pk):
    p = get_object_or_404(Pedido, pk=pk, user=request.user)
    return render(request, 'app/pedido.html', {'p': p, 'status': Pedido.STATUS, 'secao': 'kit', 'perfil': _perfil(request)})


@login_required
@require_POST
def pedido_avancar(request, pk):
    """Demonstração: avança o status da entrega."""
    p = get_object_or_404(Pedido, pk=pk, user=request.user)
    ordem = [s for s, _ in Pedido.STATUS]
    p.status = ordem[min(ordem.index(p.status) + 1, len(ordem) - 1)]
    p.save()
    return redirect('pedido', pk=pk)


# -------------------------------------------------------------- comunidade ---

@login_required
def comunidade(request):
    tipo = request.GET.get('tipo', '')
    posts = Post.objects.select_related('autor__perfil').prefetch_related(
        'curtidas', 'comentarios__autor__perfil', 'comentarios__curtidas', 'comentarios__respostas__autor__perfil',
        'comentarios__respostas__curtidas')
    if tipo:
        posts = posts.filter(tipo=tipo)
    ativas = Perfil.objects.exclude(avatar='').annotate(n=Count('user__posts')).order_by('-n')[:5]
    return render(request, 'app/comunidade.html', {
        'posts': posts, 'tipo': tipo, 'tipos': Post.TIPOS, 'perfil': _perfil(request), 'ativas': ativas,
        'secao': 'comunidade', 'total_membros': 2847 + Perfil.objects.count(),
    })


@login_required
@require_POST
def publicar(request):
    texto = request.POST.get('texto', '').strip()
    tipo = request.POST.get('tipo', 'relato')
    if not texto:
        messages.error(request, 'Escreva algo para publicar.')
        return redirect('comunidade')
    post = Post(autor=request.user, tipo=tipo, texto=texto,
                legenda_antes=request.POST.get('legenda_antes', '') or 'Antes',
                legenda_depois=request.POST.get('legenda_depois', '') or 'Depois')
    if tipo == 'antes_depois':
        post.imagem_antes = request.FILES.get('imagem_antes') or ''
        post.imagem_depois = request.FILES.get('imagem_depois') or ''
    else:
        post.imagem = request.FILES.get('imagem') or ''
    post.save()
    messages.success(request, 'Sua publicação foi compartilhada com a comunidade.')
    return redirect('comunidade')


@login_required
@require_POST
def excluir_post(request, pk):
    get_object_or_404(Post, pk=pk, autor=request.user).delete()
    return redirect('comunidade')


def _toggle(rel, user):
    if rel.filter(pk=user.pk).exists():
        rel.remove(user); return False
    rel.add(user); return True


@login_required
@require_POST
def curtir_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    ativo = _toggle(post.curtidas, request.user)
    if request.headers.get('x-requested-with') == 'fetch':
        return JsonResponse({'ativo': ativo, 'total': post.curtidas.count()})
    return redirect(f"{reverse('comunidade')}#post-{pk}")


@login_required
@require_POST
def curtir_comentario(request, pk):
    c = get_object_or_404(Comentario, pk=pk)
    ativo = _toggle(c.curtidas, request.user)
    if request.headers.get('x-requested-with') == 'fetch':
        return JsonResponse({'ativo': ativo, 'total': c.curtidas.count()})
    return redirect(f"{reverse('comunidade')}#post-{c.post_id}")


@login_required
@require_POST
def comentar(request, pk):
    post = get_object_or_404(Post, pk=pk)
    texto = request.POST.get('texto', '').strip()
    if texto:
        parent_id = request.POST.get('parent', '').strip()
        parent = Comentario.objects.filter(pk=parent_id, post=post).first() if parent_id.isdigit() else None
        if parent and parent.parent_id:
            parent = parent.parent
        Comentario.objects.create(post=post, autor=request.user, texto=texto, parent=parent)
    return redirect(f"{reverse('comunidade')}{'?tipo=' + request.POST['tipo'] if request.POST.get('tipo') else ''}#post-{pk}")


# --------------------------------------------------------------- conteúdos ---

@login_required
def conteudos(request):
    cat = request.GET.get('categoria', '')
    qs = Conteudo.objects.all()
    if cat:
        qs = qs.filter(categoria=cat)
    return render(request, 'app/conteudos.html', {
        'conteudos': qs, 'categoria': cat, 'categorias': Conteudo.CATEGORIAS, 'perfil': _perfil(request),
        'destaque': Conteudo.objects.filter(destaque=True).first(), 'secao': 'conteudos',
    })


@login_required
def conteudo(request, slug):
    c = get_object_or_404(Conteudo, slug=slug)
    return render(request, 'app/conteudo.html', {
        'c': c, 'perfil': _perfil(request), 'secao': 'conteudos',
        'relacionados': Conteudo.objects.exclude(pk=c.pk).filter(Q(categoria=c.categoria) | Q(destaque=True))[:3],
    })


# ---------------------------------------------------------- acompanhamento ---

@login_required
def acompanhamento(request):
    perfil = _perfil(request)
    if request.method == 'POST':
        respostas = {p['id']: request.POST.get(p['id'], '') for p in logica.PERGUNTAS_FEEDBACK}
        respostas['comentario'] = request.POST.get('comentario', '')
        r = logica.analisar_feedback(respostas, Produto.objects.all())
        ciclo = Feedback.objects.filter(user=request.user).count() + 1
        fb = Feedback.objects.create(user=request.user, ciclo=ciclo, respostas=respostas, **r)
        return _carregando(request, 'Analisando seu kit', [
            'Lendo seu feedback deste ciclo',
            'Comparando com as necessidades da sua avaliação',
            'Avaliando adesão e possíveis desconfortos',
            'Aplicando critérios de segurança',
            'Preparando a composição do próximo kit',
        ], reverse('feedback', args=[fb.pk]))
    return render(request, 'app/acompanhamento.html', {
        'perfil': perfil, 'perguntas': logica.PERGUNTAS_FEEDBACK,
        'historico': Feedback.objects.filter(user=request.user),
        'avaliacao': Avaliacao.objects.filter(user=request.user).first(),
        'produtos': Produto.objects.all(), 'secao': 'acompanhamento',
    })


@login_required
def feedback(request, pk):
    fb = get_object_or_404(Feedback, pk=pk, user=request.user)
    return render(request, 'app/feedback.html', {
        'fb': fb, 'perfil': _perfil(request), 'produtos': Produto.objects.all(),
        'respostas': [(q['texto'], fb.respostas.get(q['id'])) for q in logica.PERGUNTAS_FEEDBACK if fb.respostas.get(q['id'])],
        'avaliacao': Avaliacao.objects.filter(user=request.user).first(),
        'proximo': Pedido.objects.filter(user=request.user).first(), 'secao': 'acompanhamento',
    })


# ------------------------------------------------------------------ plano 2 ---

@login_required
def consultas(request):
    perfil = _perfil(request)
    if request.method == 'POST':
        prof = get_object_or_404(Profissional, pk=request.POST.get('profissional'))
        dia = datetime.strptime(request.POST['data'], '%Y-%m-%d').date()
        h, m = map(int, request.POST['hora'].split(':'))
        dt = timezone.make_aware(datetime.combine(dia, time(h, m)))
        Consulta.objects.create(user=request.user, profissional=prof, data_hora=dt,
                                modalidade=request.POST.get('modalidade', 'video'), motivo=request.POST.get('motivo', ''))
        messages.success(request, f'Consulta com {prof.nome} agendada para {dt:%d/%m} às {dt:%H:%M}.')
        return redirect('consultas')
    hoje = timezone.localdate()
    dias, d = [], hoje + timedelta(days=1)
    while len(dias) < 10:
        if d.weekday() < 6:
            dias.append(d)
        d += timedelta(days=1)
    return render(request, 'app/consultas.html', {
        'perfil': perfil, 'profissionais': Profissional.objects.filter(atende=True),
        'proximas': Consulta.objects.filter(user=request.user, status='agendada', data_hora__gte=timezone.now()).select_related('profissional'),
        'anteriores': Consulta.objects.filter(user=request.user).exclude(status='agendada', data_hora__gte=timezone.now()).select_related('profissional').order_by('-data_hora'),
        'dias': dias, 'horarios': ['08:00', '09:30', '11:00', '14:00', '15:30', '17:00', '18:30'],
        'secao': 'consultas', 'pre': request.GET.get('profissional'),
    })


@login_required
@require_POST
def cancelar_consulta(request, pk):
    c = get_object_or_404(Consulta, pk=pk, user=request.user)
    c.status = 'cancelada'; c.save()
    messages.success(request, 'Consulta cancelada.')
    return redirect('consultas')


@login_required
def registros(request):
    return render(request, 'app/registros.html', {
        'perfil': _perfil(request), 'secao': 'registros',
        'registros': Registro.objects.filter(user=request.user).select_related('profissional'),
    })


@login_required
def evolucao(request):
    avs = list(Avaliacao.objects.filter(user=request.user).order_by('criado_em'))
    fbs = list(Feedback.objects.filter(user=request.user).order_by('criado_em'))
    pontos = [{'data': a.criado_em, 'valor': a.indice_bem_estar, 'tipo': a.get_tipo_display()} for a in avs]
    # coordenadas para o gráfico SVG
    w, h, pad = 640, 220, 28
    n = len(pontos)
    for i, p in enumerate(pontos):
        p['x'] = pad + (i * (w - 2 * pad) / max(n - 1, 1))
        p['y'] = h - pad - (p['valor'] / 100) * (h - 2 * pad)
    linha = ' '.join(f"{p['x']:.0f},{p['y']:.0f}" for p in pontos)
    area = f"{pad},{h - pad} {linha} {pontos[-1]['x']:.0f},{h - pad}" if pontos else ''
    return render(request, 'app/evolucao.html', {
        'perfil': _perfil(request), 'secao': 'evolucao', 'avaliacoes': list(reversed(avs)), 'feedbacks': fbs,
        'pontos': pontos, 'linha': linha, 'area': area, 'w': w, 'h': h,
        'ultima': avs[-1] if avs else None,
        'delta': (avs[-1].indice_bem_estar - avs[0].indice_bem_estar) if len(avs) > 1 else 0,
    })


@login_required
def assinatura(request):
    perfil = _perfil(request)
    if request.method == 'POST':
        plano = int(request.POST.get('plano', perfil.plano))
        perfil.plano = plano
        if plano == 1:
            perfil.periodo_meses, perfil.valor_mensal, perfil.servicos_plano2 = 12, 149, []
        else:
            ids = ['medica', 'hormonal', 'nutri', 'kit']
            perfil.valor_mensal, _ = logica.valor_plano2(ids)
            perfil.servicos_plano2 = ids
        perfil.save()
        messages.success(request, f'Plano alterado para “{perfil.get_plano_display()}”.')
        return redirect('painel')
    total2, servicos = logica.valor_plano2(perfil.servicos_plano2)
    return render(request, 'app/assinatura.html', {
        'perfil': perfil, 'secao': 'assinatura', 'servicos': servicos, 'base2': logica.BASE_PLANO2,
        'renovacao': perfil.assinatura_inicio + timedelta(days=30 * perfil.periodo_meses),
        'pedidos': Pedido.objects.filter(user=request.user)[:5],
    })


@login_required
@require_POST
def perfil_avatar(request):
    perfil = _perfil(request)
    if request.FILES.get('avatar'):
        perfil.avatar = request.FILES['avatar']; perfil.save()
    return redirect(request.POST.get('next') or 'assinatura')
