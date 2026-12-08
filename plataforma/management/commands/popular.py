"""Popula o banco com dados de demonstração.

Uso:  python manage.py popular          (apaga e recria tudo)
"""
import random
from datetime import datetime, time, timedelta
from pathlib import Path

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files import File
from django.core.management.base import BaseCommand
from django.utils import timezone

from plataforma import logica
from plataforma.models import (Avaliacao, Comentario, Consulta, Conteudo, Depoimento, Feedback, Pedido, Perfil, Post,
                               Produto, Profissional, Registro)

ASSETS = Path(settings.BASE_DIR) / 'seed_assets'
agora = timezone.now()


def img(field, rel):
    caminho = ASSETS / rel
    with open(caminho, 'rb') as f:
        field.save(caminho.name, File(f), save=False)


def atras(dias=0, horas=0):
    return agora - timedelta(days=dias, hours=horas)


MEMBROS = [
    # username, nome, idade, cidade, foto, plano, bio
    ('mariana', 'Mariana Albuquerque', 52, 'São Paulo, SP', 'p1', 1, 'Arquiteta, mãe de dois e aprendendo a desacelerar.'),
    ('claudia', 'Cláudia Ramos', 61, 'Curitiba, PR', 'p2', 2, 'Professora aposentada, apaixonada por trilhas.'),
    ('fernanda', 'Fernanda Lopes', 47, 'Rio de Janeiro, RJ', 'p3', 1, ''),
    ('juliana', 'Juliana Mendes', 44, 'Belo Horizonte, MG', 'p4', 1, ''),
    ('patricia', 'Patrícia Nogueira', 49, 'Porto Alegre, RS', 'p5', 1, ''),
    ('renata', 'Renata Carvalho', 53, 'Florianópolis, SC', 'p6', 1, ''),
    ('camila', 'Camila Duarte', 45, 'Salvador, BA', 'p7', 1, ''),
    ('luciana', 'Luciana Prado', 50, 'Recife, PE', 'p8', 1, ''),
    ('andrea', 'Andréa Fontes', 48, 'Brasília, DF', 'p9', 1, ''),
    ('simone', 'Simone Batista', 55, 'Fortaleza, CE', 'p10', 1, ''),
    ('viviane', 'Viviane Torres', 46, 'Goiânia, GO', 'p11', 1, ''),
    ('carla', 'Carla Moreira', 51, 'Campinas, SP', 'p12', 1, ''),
]

PROFISSIONAIS = [
    ('Dra. Helena Duarte', 'Ginecologista · Climatério', 'CRM-SP 128.441', 'helena.jpg',
     'Ginecologista com 20 anos de experiência em climatério e menopausa. Coordena o protocolo clínico da L’Équilibre.',
     'A menopausa não precisa ser vivida em silêncio. Informação e acompanhamento mudam tudo.', 240),
    ('Dra. Beatriz Kato', 'Endocrinologista', 'CRM-SP 141.207', 'beatriz.jpg',
     'Especialista em metabolismo feminino, saúde óssea e composição corporal na meia-idade.',
     'Hormônios influenciam do sono ao metabolismo. Cuidar deles é cuidar da longevidade.', 260),
    ('Dra. Lívia Menezes', 'Nutróloga', 'CRM-RJ 98.552', 'priya.jpg',
     'Responsável pela validação científica dos kits de suplementação e pelas dosagens seguras.',
     'Suplementar é complementar — sempre com critério, segurança e individualidade.', 220),
    ('Dr. Rafael Antunes', 'Cardiologista', 'CRM-SP 133.918', 'rafael.jpg',
     'Dedica-se à saúde cardiovascular da mulher após a menopausa, quando o risco cardíaco aumenta.',
     'Depois dos 50, o coração da mulher pede atenção redobrada. E prevenção funciona.', 250),
]

CONTEUDOS = [
    ('Menopausa sem mitos: o que realmente acontece com seu corpo', 'menopausa', 'video', '18 min', 'Dra. Helena Duarte', 'liberdade.jpg', True, False,
     'Uma aula direta sobre as mudanças hormonais, os sintomas mais comuns e o que a ciência diz sobre cada um deles.'),
    ('Climatério: os primeiros sinais que quase ninguém percebe', 'climaterio', 'artigo', '7 min', 'Dra. Helena Duarte', 'amigas.jpg', True, False,
     'Ciclos irregulares, sono leve, irritabilidade: entenda por que o climatério começa antes do que se imagina.'),
    ('Vitamina D depois dos 40: por que ela importa tanto', 'suplementacao', 'artigo', '6 min', 'Dra. Lívia Menezes', 'gotas.jpg', True, False,
     'Ossos, imunidade, humor e músculos: o papel da vitamina D nesta fase e como garantir níveis adequados.'),
    ('Ômega 3, inflamação e saúde do coração', 'suplementacao', 'video', '12 min', 'Dr. Rafael Antunes', 'prato.jpg', False, False,
     'Como os ácidos graxos EPA e DHA atuam no corpo e por que fazem parte do kit L’Équilibre.'),
    ('Guia prático: rotina de sono para noites mais tranquilas', 'hormonal', 'guia', '10 min', 'Equipe L’Équilibre', 'sono.jpg', False, False,
     'Um passo a passo de higiene do sono adaptado às mudanças hormonais, com checklist para imprimir.'),
    ('Terapia hormonal: quando ela é indicada?', 'hormonal', 'video', '22 min', 'Dra. Beatriz Kato', 'verdes.jpg', False, True,
     'Benefícios, riscos e contraindicações da terapia hormonal. Conteúdo exclusivo do acompanhamento especializado.'),
    ('Força muscular: o melhor investimento para a longevidade', 'longevidade', 'artigo', '8 min', 'Dra. Beatriz Kato', 'treino.jpg', False, False,
     'Após os 40, perdemos massa muscular a cada ano. Veja como o treino de força protege ossos, metabolismo e autonomia.'),
    ('Alimentação anti-inflamatória na menopausa', 'longevidade', 'guia', '15 min', 'Dra. Lívia Menezes', 'salada.jpg', False, False,
     'Um cardápio de 7 dias e uma lista de compras para reduzir inflamação e apoiar o equilíbrio hormonal.'),
    ('Podcast: mulheres reais, fases reais', 'climaterio', 'podcast', '34 min', 'Comunidade L’Équilibre', 'yoga.jpg', False, False,
     'Três integrantes da comunidade contam como atravessaram o climatério — com humor, honestidade e muitas descobertas.'),
]

CORPO = """{resumo}

Durante o climatério, a produção de estrogênio e progesterona oscila e, aos poucos, diminui. Essa transição não acontece de um dia para o outro: pode durar anos e se manifesta de forma muito diferente em cada mulher. Algumas percebem primeiro o sono mais leve; outras, mudanças de humor, ondas de calor ou alterações no ciclo.

Entender o que está acontecendo é o primeiro passo para atravessar essa fase com mais autonomia. Quando sabemos que um sintoma tem explicação, ele deixa de ser um mistério — e passa a ser algo que podemos cuidar, com hábitos, acompanhamento e, quando indicado, tratamento.

Alguns pilares fazem diferença para praticamente todas as mulheres: sono regular, alimentação rica em proteínas e gorduras boas, treino de força, exposição ao sol e níveis adequados de nutrientes como vitamina D e ômega 3. A suplementação entra como apoio, nunca como substituta de uma rotina saudável.

Por fim, lembre-se: sintomas intensos, sangramentos inesperados ou qualquer mudança que preocupe devem ser avaliados por um profissional. Na L’Équilibre, a tecnologia organiza informações e acompanha sua evolução, mas as decisões sobre tratamentos são sempre tomadas por médicos habilitados."""

POSTS = [
    # autor, tipo, dias atrás, texto, imagem, antes, depois, leg_antes, leg_depois
    ('mariana', 'antes_depois', 0.2,
     'Seis meses de L’Équilibre. Na primeira foto eu dormia 4 horas por noite e vivia exausta. Hoje acordo com disposição, voltei a caminhar e até a pele mudou. Não é mágica: é constância, kit todos os dias e essa comunidade me lembrando que eu não estava sozinha. 💙',
     None, 'posts/p1_antes.jpg', 'posts/p1_depois.jpg', 'Junho', 'Dezembro'),
    ('fernanda', 'duvida', 0.6,
     'Meninas, alguém mais sente as ondas de calor piorarem à noite? Estou no 2º mês do kit e o sono já melhorou, mas o calor de madrugada continua. Vou levar isso pra próxima reavaliação, mas queria saber se é comum.',
     None, None, None, '', ''),
    ('renata', 'antes_depois', 1.3,
     'Antes e depois de 4 meses. Eu me sentia apagada, sem vontade de nada. Hoje me reconheço de novo no espelho. Obrigada a cada uma que comentou nos meus posts nos dias difíceis.',
     None, 'posts/p6_antes.jpg', 'posts/p6_depois.jpg', 'Agosto', 'Dezembro'),
    ('claudia', 'conquista', 2,
     'Completei minha primeira trilha de 10 km aos 61 anos! Há um ano eu tinha dores nas articulações só de subir escada. Com o acompanhamento da Dra. Beatriz, treino de força e o kit, voltei a fazer o que amo. 🏔️',
     'posts/liberdade.jpg', None, None, '', ''),
    ('claudia', 'antes_depois', 2.3,
     'Cinco meses de acompanhamento especializado. Na primeira foto eu acordava 4 vezes por noite com calor e vivia com dor nos joelhos. Hoje durmo bem, treino 2x por semana e voltei às trilhas. A Dra. Helena, a Dra. Beatriz e a Dra. Lívia cuidaram de cada detalhe. Não desistam de se cuidar! 💙',
     None, 'posts/p2_antes.jpg', 'posts/p2_depois.jpg', 'Julho', 'Dezembro'),
    ('luciana', 'dica', 2.6,
     'Dica que mudou minhas manhãs: deixo o kit ao lado da garrafinha de água na mesa do café. Nunca mais esqueci! E tomo o Ômega 3 junto com o almoço pra não ficar com aquele gosto.',
     'posts/gotas.jpg', None, None, '', ''),
    ('camila', 'relato', 3.4,
     'Comecei a fazer yoga três vezes por semana depois de assistir à aula sobre sono aqui na biblioteca. Não imaginava que respiração fizesse tanta diferença na ansiedade.',
     'posts/yoga.jpg', None, None, '', ''),
    ('patricia', 'antes_depois', 4.2,
     'Minhas noites: antes e depois. Antes, a cama era sinônimo de rolar de um lado pro outro. Hoje é sinônimo de descanso. Com a rotina de sono do guia + o kit no almoço, finalmente durmo a noite toda.',
     None, 'posts/sono_antes.jpg', 'posts/yoga.jpg', 'Antes', 'Hoje'),
    ('simone', 'dica', 5,
     'Compartilhando meu almoço anti-inflamatório da semana, inspirado no guia da Dra. Lívia. Prato colorido, muita proteína e azeite. Quem quiser a receita, comenta aqui!',
     'posts/prato.jpg', None, None, '', ''),
    ('juliana', 'duvida', 6,
     'Tenho 44 e o ciclo começou a ficar irregular. Ainda não sei se é climatério. Vocês fizeram exames antes de começar? Estou pensando em migrar para o Plano 2 pra ter acompanhamento médico.',
     None, None, None, '', ''),
    ('andrea', 'conquista', 7,
     '3 meses de treino de força! Comecei com medo e hoje levanto peso duas vezes por semana. Minha densidade óssea agradece (e meu humor também).',
     'posts/treino.jpg', None, None, '', ''),
    ('viviane', 'relato', 9,
     'Encontro com as amigas da comunidade aqui de Goiânia! Quem diria que um grupo online viraria amizade de verdade. 💙',
     'posts/amigas.jpg', None, None, '', ''),
    ('carla', 'relato', 11,
     'Salada de pote pra semana toda. Pequenas escolhas, grandes mudanças. Estou no ciclo 3 e a disposição está outra.',
     'posts/salada.jpg', None, None, '', ''),
]

COMENTARIOS = {
    0: [('claudia', 'Mariana, que transformação! Dá pra ver no seu olhar. Parabéns pela constância. 💙', [
            ('mariana', 'Obrigada, Cláudia! Você foi uma das primeiras a me acolher aqui.'),
            ('renata', 'Concordo, o brilho no olhar entrega tudo!')]),
        ('juliana', 'Que inspiração! Também durmo muito mal. Quanto tempo levou pra sentir diferença no sono?', [
            ('mariana', 'Uns 2 meses pra notar de verdade, Ju. Mas o que mais ajudou foi ajustar o horário do kit pro almoço e criar uma rotina pra dormir.')]),
        ('simone', 'Linda! Salvando pra lembrar nos dias difíceis.', [])],
    1: [('luciana', 'Comigo era igual! Ajudou muito dormir com o quarto mais fresco e evitar álcool à noite.', [
            ('fernanda', 'Vou testar, obrigada Lu!')]),
        ('claudia', 'Fala disso na reavaliação, sim. No meu caso, no Plano 2, a Dra. Helena avaliou outras opções comigo.', [])],
    2: [('camila', 'Renata, você está radiante! Obrigada por compartilhar.', []),
        ('mariana', 'Que orgulho de acompanhar sua evolução aqui! 💙', [('renata', 'Você me inspirou a postar, Mari!')])],
    3: [('andrea', 'Que conquista, Cláudia! Força muscular é tudo.', []),
        ('carla', 'Meta de vida: chegar aos 61 assim!', [('claudia', 'Vai chegar melhor ainda, Carla! 😄')])],
    5: [('viviane', 'Fiz igual e funcionou!', [])],
    6: [('fernanda', 'Qual aula você assistiu? Quero muito começar.', [('camila', 'A do guia de sono, na biblioteca de conteúdos! Tem uma parte só de respiração.')])],
    7: [('mariana', 'Esse guia de sono é maravilhoso mesmo.', [])],
    8: [('carla', 'Quero a receita!', [('simone', 'Já te mando, Carla! Frango grelhado, quinoa, folhas, abacate e ovo.')]), ('luciana', 'Lindo demais esse prato.', [])],
    9: [('claudia', 'Ju, no Plano 2 a médica pediu exames hormonais e de vitamina D logo na primeira consulta. Valeu muito a pena.', [('juliana', 'Obrigada! Acho que vou migrar.')])],
    10: [('renata', 'Musa! Também quero começar.', [])],
    11: [('mariana', 'Que lindas! Precisamos de um encontro em SP também.', [('viviane', 'Bora organizar! 💙')])],
    4: [('mariana', 'Cláudia, que alegria ver isso! Você é inspiração pra todas nós. 💙', [('claudia', 'Obrigada, Mari! A gente chega lá juntas.')]),
        ('juliana', 'Foi isso que me fez decidir pelo Plano 2. Como funcionou a avaliação hormonal?', [
            ('claudia', 'A Dra. Beatriz pediu exames e avaliou meu histórico antes de qualquer decisão. Tudo com muita calma e explicação.')]),
        ('renata', 'Que sorriso! 😍', [])],
}


class Command(BaseCommand):
    help = 'Popula o banco com dados de demonstração da L’Équilibre'

    def handle(self, *args, **opts):
        random.seed(42)
        self.stdout.write('Limpando dados…')
        for m in [Comentario, Post, Feedback, Pedido, Avaliacao, Consulta, Registro, Conteudo, Depoimento, Profissional, Produto, Perfil]:
            m.objects.all().delete()
        User.objects.exclude(is_superuser=True).delete()
        import shutil
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)  # evita arquivos duplicados a cada execução
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@lequilibre.demo', 'admin')

        # produtos
        vitd = Produto.objects.create(
            nome='Vitamina D', subtitulo='Ossos, imunidade e humor', ordem=1, cor='#1d5fc4',
            finalidade='Apoia a saúde óssea, a força muscular, a imunidade e o equilíbrio do humor — necessidades que aumentam com a queda do estrogênio.',
            beneficios=['Saúde óssea', 'Imunidade', 'Humor', 'Força muscular'],
            dosagem='2.000 UI', modo_uso='2 cápsulas no almoço', apresentacao='60 cápsulas')
        omega = Produto.objects.create(
            nome='Ômega 3', subtitulo='Coração, cérebro e articulações', ordem=2, cor='#2c9fa3',
            finalidade='EPA e DHA de alta concentração para a saúde cardiovascular, a memória e o conforto das articulações.',
            beneficios=['Coração', 'Memória e foco', 'Articulações', 'Pele'],
            dosagem='1.000 mg (EPA 540 + DHA 360)', modo_uso='2 cápsulas com a refeição principal', apresentacao='60 cápsulas')
        produtos = [vitd, omega]

        # profissionais
        profs = []
        for nome, esp, reg, foto, bio, cit, valor in PROFISSIONAIS:
            p = Profissional(nome=nome, especialidade=esp, registro=reg, bio=bio, citacao=cit, valor_consulta=valor)
            img(p.foto, f'medicos/{foto}'); p.save(); profs.append(p)

        # membros
        perfis = {}
        for i, (username, nome, idade, cidade, foto, plano, bio) in enumerate(MEMBROS):
            u = User.objects.create_user(username, f'{username}@lequilibre.demo', 'demo1234', first_name=nome.split()[0])
            servicos = ['medica', 'hormonal', 'nutri', 'kit'] if plano == 2 else []
            valor = logica.valor_plano2(servicos)[0] if plano == 2 else 149
            pf = Perfil(user=u, nome=nome, idade=idade, cidade=cidade, bio=bio, plano=plano, valor_mensal=valor,
                        servicos_plano2=servicos, assinatura_inicio=(agora - timedelta(days=30 * (6 - i % 5) + 12)).date())
            img(pf.avatar, f'pessoas/{foto}.jpg')
            pf.save(); perfis[username] = pf

        enderecos = {
            'mariana': ('05415-030', 'Rua Fradique Coutinho', '1120', 'Apto 82', 'Pinheiros', 'São Paulo', 'SP'),
            'claudia': ('80240-210', 'Rua Padre Anchieta', '455', '', 'Bigorrilho', 'Curitiba', 'PR'),
            'renata': ('88015-200', 'Rua Bocaiúva', '2030', 'Casa', 'Centro', 'Florianópolis', 'SC'),
            'patricia': ('90570-020', 'Rua Padre Chagas', '310', 'Apto 41', 'Moinhos de Vento', 'Porto Alegre', 'RS'),
        }
        for u, (cep, end, num, comp, bairro, cid, uf) in enderecos.items():
            pf = perfis[u]
            pf.cep, pf.endereco, pf.numero, pf.complemento, pf.bairro, pf.cidade_entrega, pf.uf = cep, end, num, comp, bairro, cid, uf
            pf.cpf, pf.telefone = '123.456.789-00', '(11) 98888-0000'
            pf.save()
        claudia = perfis['claudia']
        claudia.bio = 'Professora aposentada, apaixonada por trilhas e pelos netos.'
        claudia.forma_pagamento = 'cartao'
        claudia.assinatura_inicio = (agora - timedelta(days=165)).date()
        claudia.preferencias_kit = {'horario': 'No almoço', 'formato': 'Cápsulas menores', 'restricoes': ['Sem gosto de peixe'],
                                    'objetivo': 'Ossos', 'obs': '', 'atualizado': (agora - timedelta(days=20)).strftime('%d/%m/%Y')}
        claudia.save()

        # avaliações (todas as integrantes têm uma triagem)
        base = {
            'idade': '50 – 54', 'cidade': '', 'saude': 'Regular, alguns sintomas me incomodam',
            'objetivos': ['Energia e disposição', 'Qualidade do sono', 'Humor e ansiedade'], 'objetivo_texto': '',
            'ciclo': 'Minha menstruação começou a ficar irregular', 'mudanca_ciclo': 'Fluxo mais leve ou espaçado',
            'sintomas': ['Ondas de calor', 'Insônia', 'Cansaço', 'Irritabilidade', 'Dores articulares'],
            'tempo': '1 a 3 anos', 'impacto': '3', 'bem_estar': {'sono': 'Ruim', 'disposicao': 'Regular', 'humor': 'Regular'},
            'condicoes': ['Nenhuma'], 'tratamentos': ['Não utilizo nada'], 'tratamentos_texto': '',
            'historico_pessoal': ['Nenhum'], 'historico_familiar': ['Osteoporose'],
            'interesse_medico': 'Não, prefiro começar pela suplementação', 'alertas': ['Nenhum destes'],
        }
        for username, pf in perfis.items():
            r = dict(base, cidade=pf.cidade)
            if pf.plano == 2:
                r.update(interesse_medico='Sim, quero avaliar essa possibilidade', impacto='4',
                         sintomas=base['sintomas'] + ['Suores noturnos', 'Ganho de peso'], historico_familiar=['Doença cardiovascular'])
            a = logica.analisar_triagem(r)
            Avaliacao.objects.create(user=pf.user, respostas=r, plano_recomendado=a['plano_recomendado'], motivos=a['motivos'],
                                     necessidades=a['necessidades'], alertas=a['alertas'], nivel_alerta=a['nivel_alerta'],
                                     indice_bem_estar=a['indice_bem_estar'], criado_em=datetime.combine(pf.assinatura_inicio, time(10), tzinfo=agora.tzinfo))

        # evolução das contas principais
        for username, valores in {'mariana': [44, 58, 67, 74], 'claudia': [32, 41, 52, 63, 71], 'renata': [41, 55, 66]}.items():
            pf = perfis[username]
            primeira = pf.user.avaliacoes.first()
            primeira.indice_bem_estar = valores[0]; primeira.save()
            n = len(valores)
            for k, v in enumerate(valores[1:], start=1):
                r = dict(primeira.respostas)
                r['sintomas'] = primeira.respostas['sintomas'][:max(1, 5 - k * 2)]
                r['bem_estar'] = {'sono': 'Bom' if k > 1 else 'Regular', 'disposicao': 'Bom', 'humor': 'Bom' if k > 2 else 'Regular'}
                a = logica.analisar_triagem(r)
                Avaliacao.objects.create(user=pf.user, tipo='reavaliacao', respostas=r, plano_recomendado=pf.plano,
                                         motivos=a['motivos'], necessidades=a['necessidades'], alertas=[], indice_bem_estar=v,
                                         criado_em=atras(dias=(n - k) * 45 - 10))

        # pedidos
        def pedido(u, ciclo, dias, status):
            pf = perfis[u]
            p = Pedido.objects.create(user=pf.user, numero=f'LEQ-{48210 + ciclo * 7 + len(u)}', ciclo=ciclo,
                                      endereco=pf.endereco_completo or pf.cidade, data_entrega=(agora + timedelta(days=dias)).date(),
                                      status=status, rastreio=f'BR{random.randint(100000000, 999999999)}LQ',
                                      criado_em=agora + timedelta(days=dias - 5))
            p.produtos.set(produtos)
        for c in range(1, 6):
            pedido('mariana', c, -30 * (5 - c) - 4, 'entregue')
        pedido('mariana', 6, 3, 'transporte')
        for c in range(1, 6):
            pedido('claudia', c, -30 * (5 - c) - 8, 'entregue')
        pedido('claudia', 6, 4, 'separacao')
        pedido('renata', 1, -60, 'entregue'); pedido('renata', 2, -30, 'entregue'); pedido('renata', 3, 2, 'transporte')

        # feedbacks (acompanhamento)
        fbs = {
            'mariana': [
                {'geral': 'Um pouco melhor', 'energia': 'Melhorou', 'sono': 'Igual', 'humor': 'Igual', 'articulacoes': 'Igual', 'regularidade': 'Esqueci com frequência', 'efeitos': 'Gosto residual de peixe'},
                {'geral': 'Um pouco melhor', 'energia': 'Melhorou', 'sono': 'Melhorou', 'humor': 'Igual', 'articulacoes': 'Igual', 'regularidade': 'Quase todos os dias', 'efeitos': 'Gosto residual de peixe'},
                {'geral': 'Muito melhor', 'energia': 'Melhorou', 'sono': 'Melhorou', 'humor': 'Melhorou', 'articulacoes': 'Igual', 'regularidade': 'Todos os dias', 'efeitos': 'Nenhum', 'comentario': 'Estou dormindo a noite toda pela primeira vez em anos!'},
            ],
            'claudia': [
                {'geral': 'Igual', 'energia': 'Igual', 'sono': 'Igual', 'humor': 'Igual', 'articulacoes': 'Piorou', 'regularidade': 'Quase todos os dias', 'efeitos': 'Gosto residual de peixe', 'comentario': 'As dores no joelho continuam e o calor à noite também.'},
                {'geral': 'Um pouco melhor', 'energia': 'Melhorou', 'sono': 'Igual', 'humor': 'Melhorou', 'articulacoes': 'Igual', 'regularidade': 'Todos os dias', 'efeitos': 'Nenhum'},
                {'geral': 'Muito melhor', 'energia': 'Melhorou', 'sono': 'Melhorou', 'humor': 'Melhorou', 'articulacoes': 'Melhorou', 'regularidade': 'Todos os dias', 'efeitos': 'Nenhum', 'comentario': 'Completei uma trilha de 10 km! Dormindo bem e sem dor.'},
            ],
            'renata': [
                {'geral': 'Igual', 'energia': 'Igual', 'sono': 'Piorou', 'humor': 'Igual', 'articulacoes': 'Igual', 'regularidade': 'Esqueci com frequência', 'efeitos': 'Desconforto gástrico leve'},
                {'geral': 'Muito melhor', 'energia': 'Melhorou', 'sono': 'Melhorou', 'humor': 'Melhorou', 'articulacoes': 'Melhorou', 'regularidade': 'Todos os dias', 'efeitos': 'Nenhum'},
            ],
        }
        for u, lista in fbs.items():
            for k, r in enumerate(lista, start=1):
                a = logica.analisar_feedback(r, produtos)
                Feedback.objects.create(user=perfis[u].user, ciclo=k, respostas=r, criado_em=atras(dias=(len(lista) - k) * 30 + 6), **a)

        # Plano 2: consultas e registros
        helena, beatriz, livia, rafael = profs
        def dt(dias, h, m=0):
            d = (agora + timedelta(days=dias)).date()
            return timezone.make_aware(datetime.combine(d, time(h, m)))
        us = perfis['claudia'].user
        for prof, dias, h, m, status, mod, motivo in [
            (helena, -150, 9, 30, 'realizada', 'video', 'Primeira consulta · climatério'),
            (livia, -128, 14, 0, 'realizada', 'video', 'Validação do kit e análise de exames'),
            (beatriz, -95, 11, 0, 'realizada', 'presencial', 'Avaliação hormonal e densitometria'),
            (rafael, -70, 15, 30, 'realizada', 'presencial', 'Risco cardiovascular'),
            (beatriz, -40, 10, 0, 'realizada', 'video', 'Retorno: início do tratamento indicado'),
            (helena, -12, 9, 30, 'realizada', 'video', 'Acompanhamento mensal'),
            (livia, -60, 16, 0, 'cancelada', 'video', 'Ajuste do plano alimentar'),
            (beatriz, 3, 11, 0, 'agendada', 'video', 'Retorno da terapia hormonal'),
            (livia, 9, 14, 0, 'agendada', 'video', 'Reavaliação do kit e plano alimentar'),
            (rafael, 16, 15, 30, 'agendada', 'presencial', 'Check-up cardiovascular semestral'),
        ]:
            Consulta.objects.create(user=us, profissional=prof, data_hora=dt(dias, h, m), status=status, modalidade=mod, motivo=motivo)
        regs = [
            (helena, 'nota', 150, 'Primeira consulta: climatério',
             'Paciente de 61 anos, sem menstruar há 9 anos. Relata ondas de calor noturnas (4 a 5 por noite), insônia de manutenção, dores em joelhos e cansaço. Histórico familiar de doença cardiovascular (pai).\n\nConduta: solicitar exames laboratoriais e de imagem, manter suplementação de base (vitamina D e ômega 3) e iniciar treino de força 2x/semana. Encaminhar para endocrinologia e cardiologia.'),
            (helena, 'exame', 150, 'Solicitação de exames',
             '• Hemograma completo\n• FSH, LH e estradiol\n• TSH e T4 livre\n• 25-OH vitamina D\n• Perfil lipídico, glicemia e hemoglobina glicada\n• Densitometria óssea\n• Mamografia e ultrassom transvaginal\n• Eletrocardiograma'),
            (livia, 'resultado', 128, 'Resultado: vitamina D e perfil lipídico',
             'Vitamina D: 21 ng/mL (insuficiente). Triglicerídeos 182 mg/dL (levemente elevados). Glicemia normal.\n\nKit validado: Vitamina D 2.000 UI/dia e Ômega 3 1.000 mg/dia, em cápsulas menores. Repetir dosagem em 90 dias.'),
            (beatriz, 'resultado', 95, 'Resultado: densitometria óssea',
             'Osteopenia em coluna lombar (T-score −1,8). Fêmur dentro da normalidade.\n\nOrientação: manter vitamina D, garantir cálcio na alimentação e intensificar o treino de força. Nova densitometria em 12 meses.'),
            (rafael, 'nota', 70, 'Avaliação cardiovascular',
             'Pressão arterial 128/82 mmHg. Eletrocardiograma normal. Risco cardiovascular baixo a intermediário pelo histórico familiar.\n\nSem contraindicação cardiológica para a terapia avaliada pela endocrinologia. Manter atividade física e ômega 3.'),
            (beatriz, 'plano', 40, 'Decisão médica: terapia hormonal',
             'Após avaliação dos exames, do histórico pessoal e familiar e do parecer cardiológico, foi indicada terapia hormonal transdérmica em dose baixa, com acompanhamento a cada 3 meses.\n\nPrescrição entregue em consulta. Esta decisão foi tomada pela médica responsável; a plataforma apenas registra a orientação.'),
            (livia, 'plano', 30, 'Plano de cuidado: próximos 90 dias',
             '1. Kit diário no almoço (cápsulas menores)\n2. Treino de força 2x/semana + caminhada ou trilha 2x/semana\n3. Rotina de sono (guia na biblioteca)\n4. Proteína em todas as refeições e cálcio na alimentação\n5. Retorno com endocrinologia em 6 semanas'),
            (helena, 'orientacao', 12, 'Acompanhamento mensal',
             'Ondas de calor reduziram de 5 para 1 por noite. Sono de 7 horas. Dores articulares em melhora.\n\nManter o plano atual. Próxima mamografia em março.'),
            (livia, 'resultado', 12, 'Resultado: nova dosagem de vitamina D',
             'Vitamina D: 38 ng/mL (adequada). Triglicerídeos 141 mg/dL.\n\nManter o kit sem alterações no próximo ciclo.'),
        ]
        for prof, tipo, dias, titulo, texto in regs:
            Registro.objects.create(user=us, profissional=prof, tipo=tipo, titulo=titulo, texto=texto, data=(agora - timedelta(days=dias)).date())

        # comunidade
        users = {u: perfis[u].user for u in perfis}
        todos = list(users.values())
        post_objs = []
        for i, (autor, tipo, dias, texto, im, antes, depois, la, ld) in enumerate(POSTS):
            p = Post(autor=users[autor], tipo=tipo, texto=texto, legenda_antes=la, legenda_depois=ld, criado_em=atras(dias=dias))
            if im: img(p.imagem, im)
            if antes: img(p.imagem_antes, antes)
            if depois: img(p.imagem_depois, depois)
            p.save()
            n = max(3, 11 - i) if tipo != 'duvida' else 3
            p.curtidas.set(random.sample([u for u in todos if u != p.autor], min(n, len(todos) - 1)))
            post_objs.append(p)
        for idx, lista in COMENTARIOS.items():
            p = post_objs[idx]
            base_t = p.criado_em
            for j, (autor, texto, respostas) in enumerate(lista):
                c = Comentario.objects.create(post=p, autor=users[autor], texto=texto, criado_em=base_t + timedelta(minutes=40 * (j + 1)))
                c.curtidas.set(random.sample(todos, random.randint(1, 5)))
                for k, (ra, rt) in enumerate(respostas):
                    r = Comentario.objects.create(post=p, autor=users[ra], parent=c, texto=rt, criado_em=c.criado_em + timedelta(minutes=25 * (k + 1)))
                    r.curtidas.set(random.sample(todos, random.randint(0, 3)))

        # conteúdos
        from django.utils.text import slugify
        for titulo, cat, fmt, dur, autor, imagem, destaque, plano2, resumo in CONTEUDOS:
            c = Conteudo(titulo=titulo, slug=slugify(titulo)[:50], categoria=cat, formato=fmt, duracao=dur, autor=autor,
                         resumo=resumo, corpo=CORPO.format(resumo=resumo), destaque=destaque, exclusivo_plano2=plano2)
            img(c.imagem, f'conteudos/{imagem}'); c.save()

        # depoimentos (landing)
        deps = [
            ('Fernanda', 47, 'Rio de Janeiro', 'p3', '4 meses', 'Eu achava que cansaço e irritação eram “normais da idade”. A avaliação me mostrou que não precisava ser assim. Hoje tenho energia até no fim do dia.'),
            ('Luciana', 50, 'Recife', 'p8', '7 meses', 'A comunidade foi o que mais me surpreendeu. Ler o relato de outras mulheres me fez entender o que eu estava vivendo — e rir de muita coisa também.'),
            ('Simone', 55, 'Fortaleza', 'p10', '1 ano', 'Pela primeira vez sinto que alguém acompanha minha saúde de verdade, mês a mês. E o kit chega certinho na data que eu escolho.'),
        ]
        for nome, idade, cidade, foto, tempo, texto in deps:
            d = Depoimento(nome=nome, idade=idade, cidade=cidade, tempo=tempo, texto=texto)
            img(d.foto, f'pessoas/{foto}.jpg'); d.save()

        self.stdout.write(self.style.SUCCESS(
            f'Pronto! {len(perfis)} integrantes, {Post.objects.count()} posts, {Comentario.objects.count()} comentários, '
            f'{Conteudo.objects.count()} conteúdos. Login demo: mariana / claudia (senha demo1234) · admin/admin'))
