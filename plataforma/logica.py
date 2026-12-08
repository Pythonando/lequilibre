"""Regras da demonstração.

A "IA" aqui é simulada por regras simples e transparentes. Ela organiza as
respostas, identifica necessidades relatadas e sugere um caminho. Não faz
diagnóstico, não indica medicamentos e encaminha para profissionais quando há
sinais de alerta.
"""
from datetime import date, timedelta
from decimal import Decimal

# ---------------------------------------------------------------- triagem ----

ETAPAS = [
    {
        'slug': 'voce',
        'titulo': 'Conhecendo você',
        'subtitulo': 'Vamos começar entendendo o seu momento. Essas informações nos ajudam a personalizar sua experiência na L’Équilibre.',
        'perguntas': [
            {'id': 'idade', 'tipo': 'chips', 'texto': 'Qual é a sua idade?',
             'opcoes': ['35 – 39', '40 – 44', '45 – 49', '50 – 54', '55 – 59', '60+'], 'col': 'full'},
            {'id': 'cidade', 'tipo': 'texto', 'texto': 'Em qual cidade/estado você mora?',
             'placeholder': 'Ex.: São Paulo, SP', 'icone': 'pin', 'col': 'half'},
            {'id': 'saude', 'tipo': 'radio', 'texto': 'Como você descreveria sua saúde e qualidade de vida atualmente?',
             'opcoes': ['Muito boa, quero manter e prevenir', 'Boa, mas sinto que algo mudou',
                        'Regular, alguns sintomas me incomodam', 'Ruim, minha rotina está sendo afetada'], 'col': 'half'},
            {'id': 'objetivos', 'tipo': 'multi', 'texto': 'O que fez você procurar a L’Équilibre e o que gostaria de melhorar?',
             'opcoes': ['Energia e disposição', 'Qualidade do sono', 'Humor e ansiedade', 'Controle de peso',
                        'Ondas de calor', 'Libido', 'Pele, cabelo e unhas', 'Saúde óssea', 'Memória e foco',
                        'Prevenção e longevidade'], 'col': 'full'},
            {'id': 'objetivo_texto', 'tipo': 'textarea', 'texto': 'Se quiser, conte com suas palavras',
             'placeholder': 'Ex.: Tenho acordado várias vezes à noite e me sinto sem energia durante o dia…', 'col': 'full', 'opcional': True},
        ],
    },
    {
        'slug': 'hormonal',
        'titulo': 'Saúde hormonal e sintomas',
        'subtitulo': 'Cada mulher vive essa fase de um jeito. Conte o que você tem percebido no seu corpo e nas suas emoções.',
        'perguntas': [
            {'id': 'ciclo', 'tipo': 'radio', 'texto': 'Como está seu ciclo menstrual atualmente?',
             'opcoes': ['Ainda menstruo regularmente', 'Minha menstruação começou a ficar irregular',
                        'Estou há alguns meses sem menstruar', 'Estou há mais de 12 meses sem menstruar',
                        'Não tenho certeza'], 'col': 'half'},
            {'id': 'mudanca_ciclo', 'tipo': 'radio', 'texto': 'Percebeu alguma mudança recente no ciclo?',
             'opcoes': ['Não percebi mudanças', 'Fluxo mais intenso', 'Fluxo mais leve ou espaçado',
                        'Ciclos mais curtos', 'Sangramento fora do período esperado'], 'col': 'half'},
            {'id': 'sintomas', 'tipo': 'multi', 'texto': 'Quais sintomas ou mudanças físicas e emocionais tem sentido?',
             'opcoes': ['Ondas de calor', 'Suores noturnos', 'Insônia', 'Cansaço', 'Ansiedade', 'Irritabilidade',
                        'Tristeza ou desânimo', 'Baixa libido', 'Ressecamento vaginal', 'Ganho de peso',
                        'Névoa mental', 'Dores articulares', 'Queda de cabelo', 'Palpitações'], 'col': 'full'},
            {'id': 'tempo', 'tipo': 'chips', 'texto': 'Há quanto tempo percebe essas mudanças?',
             'opcoes': ['Menos de 3 meses', '3 a 12 meses', '1 a 3 anos', 'Mais de 3 anos'], 'col': 'half'},
            {'id': 'impacto', 'tipo': 'escala', 'texto': 'Quanto elas afetam sua rotina?',
             'min_label': 'Quase nada', 'max_label': 'Muito', 'col': 'half'},
            {'id': 'bem_estar', 'tipo': 'matriz', 'texto': 'Como estão seu sono, disposição e humor?',
             'linhas': [('sono', 'Sono'), ('disposicao', 'Disposição'), ('humor', 'Humor')],
             'opcoes': ['Bom', 'Regular', 'Ruim'], 'col': 'full'},
        ],
    },
    {
        'slug': 'historico',
        'titulo': 'Histórico de saúde',
        'subtitulo': 'Essas respostas garantem que qualquer sugestão respeite sua segurança. Elas ficam protegidas e só são vistas pela equipe responsável.',
        'perguntas': [
            {'id': 'condicoes', 'tipo': 'multi', 'texto': 'Possui alguma condição de saúde ou diagnóstico médico?',
             'opcoes': ['Hipertensão', 'Diabetes ou pré-diabetes', 'Hipotireoidismo', 'Osteopenia ou osteoporose',
                        'Endometriose ou miomas', 'Depressão ou ansiedade', 'Colesterol alto', 'Nenhuma'], 'col': 'full'},
            {'id': 'tratamentos', 'tipo': 'multi', 'texto': 'Utiliza algum medicamento, suplemento ou tratamento hormonal?',
             'opcoes': ['Não utilizo nada', 'Medicamentos de uso contínuo', 'Suplementos',
                        'Anticoncepcional', 'Terapia hormonal', 'Anticoagulante'], 'col': 'half'},
            {'id': 'tratamentos_texto', 'tipo': 'texto', 'texto': 'Quais? (opcional)',
             'placeholder': 'Ex.: Losartana 50mg, Vitamina C…', 'col': 'half', 'opcional': True},
            {'id': 'historico_pessoal', 'tipo': 'multi', 'texto': 'Histórico pessoal de doenças importantes',
             'opcoes': ['Câncer de mama', 'Outro câncer', 'Trombose ou embolia', 'AVC', 'Infarto ou doença cardíaca',
                        'Diabetes', 'Nenhum'], 'col': 'half'},
            {'id': 'historico_familiar', 'tipo': 'multi', 'texto': 'Histórico familiar (pais e irmãos)',
             'opcoes': ['Câncer de mama ou ovário', 'Outro câncer', 'Trombose', 'Diabetes',
                        'Doença cardiovascular', 'Osteoporose', 'Nenhum'], 'col': 'half'},
            {'id': 'interesse_medico', 'tipo': 'radio', 'texto': 'Gostaria de avaliação médica para terapia hormonal ou tratamento para controle de peso?',
             'opcoes': ['Sim, quero avaliar essa possibilidade', 'Talvez, gostaria de entender melhor',
                        'Não, prefiro começar pela suplementação'], 'col': 'half'},
            {'id': 'alertas', 'tipo': 'multi', 'texto': 'Nas últimas semanas, você teve algum destes sinais?',
             'opcoes': ['Sangramento após 12 meses sem menstruar', 'Sangramento muito intenso',
                        'Dor no peito ou falta de ar', 'Inchaço e dor em uma das pernas',
                        'Pensamentos de se machucar', 'Nódulo na mama', 'Nenhum destes'], 'col': 'half', 'destaque': True},
        ],
    },
]

PERGUNTAS = {p['id']: p for e in ETAPAS for p in e['perguntas']}


def _lista(r, chave):
    v = r.get(chave) or []
    return [x for x in v if not x.startswith('Nenhum') and x != 'Não utilizo nada']


def analisar_triagem(r):
    """Recebe o dict de respostas e devolve a análise simulada."""
    sintomas = _lista(r, 'sintomas')
    objetivos = r.get('objetivos') or []
    impacto = int(r.get('impacto') or 3)
    bem = r.get('bem_estar') or {}
    ruins = [k for k, v in bem.items() if v == 'Ruim']
    pessoal = _lista(r, 'historico_pessoal')
    familiar = _lista(r, 'historico_familiar')
    tratamentos = _lista(r, 'tratamentos')
    interesse = r.get('interesse_medico', '')
    sinais = _lista(r, 'alertas')

    # --- necessidades identificadas
    necessidades = []
    mapa = [
        ({'Insônia', 'Suores noturnos'}, {'Qualidade do sono'}, 'Sono e recuperação'),
        ({'Cansaço', 'Névoa mental'}, {'Energia e disposição', 'Memória e foco'}, 'Energia e clareza mental'),
        ({'Ansiedade', 'Irritabilidade', 'Tristeza ou desânimo'}, {'Humor e ansiedade'}, 'Equilíbrio emocional'),
        ({'Ondas de calor', 'Palpitações'}, {'Ondas de calor'}, 'Sintomas vasomotores'),
        ({'Dores articulares'}, {'Saúde óssea'}, 'Ossos e articulações'),
        ({'Ganho de peso'}, {'Controle de peso'}, 'Metabolismo e composição corporal'),
        ({'Baixa libido', 'Ressecamento vaginal'}, {'Libido'}, 'Saúde íntima e libido'),
        ({'Queda de cabelo'}, {'Pele, cabelo e unhas'}, 'Pele, cabelo e unhas'),
    ]
    for s_set, o_set, nome in mapa:
        if s_set & set(sintomas) or o_set & set(objetivos):
            necessidades.append(nome)
    if 'Prevenção e longevidade' in objetivos or not necessidades:
        necessidades.append('Prevenção e longevidade')

    # --- índice de bem-estar (0-100), quanto maior, melhor
    indice = 100 - len(sintomas) * 4 - (impacto - 1) * 7 - len(ruins) * 6
    indice = max(18, min(95, indice))

    # --- alertas (a IA não diagnostica; apenas orienta a procurar atendimento)
    alertas, nivel = [], ''
    urgentes = {
        'Dor no peito ou falta de ar': 'Dor no peito ou falta de ar podem indicar uma situação que precisa de avaliação imediata. Procure um pronto-socorro ou ligue 192 (SAMU).',
        'Inchaço e dor em uma das pernas': 'Inchaço e dor em apenas uma perna precisam ser avaliados com urgência, especialmente com histórico de trombose.',
        'Pensamentos de se machucar': 'Você não está sozinha. Ligue 188 (CVV, 24h e gratuito) ou procure um pronto atendimento. Falar com alguém agora faz diferença.',
    }
    orientacao = {
        'Sangramento após 12 meses sem menstruar': 'Sangramento após 12 meses sem menstruar deve ser avaliado por ginecologista. Agende uma consulta nos próximos dias.',
        'Sangramento muito intenso': 'Sangramento muito intenso merece avaliação ginecológica. Se houver tontura ou fraqueza, procure atendimento imediato.',
        'Nódulo na mama': 'Qualquer nódulo na mama deve ser avaliado por um médico. Agende uma consulta e, se possível, leve seus últimos exames.',
    }
    for s in sinais:
        if s in urgentes:
            alertas.append(urgentes[s]); nivel = 'urgencia'
        elif s in orientacao:
            alertas.append(orientacao[s]); nivel = nivel or 'orientacao'
    if r.get('mudanca_ciclo') == 'Sangramento fora do período esperado' and not nivel:
        alertas.append('Sangramentos fora do período esperado devem ser conversados com seu ginecologista.')
        nivel = 'orientacao'
    risco_hist = {'Câncer de mama', 'Trombose ou embolia', 'AVC', 'Infarto ou doença cardíaca'}
    if risco_hist & set(pessoal):
        alertas.append('Pelo seu histórico pessoal, qualquer suplementação ou tratamento deve ser validado com seu médico antes de começar.')
        nivel = nivel or 'orientacao'
    if 'Anticoagulante' in tratamentos:
        alertas.append('Você utiliza anticoagulante: o Ômega 3 só será liberado após validação do profissional da L’Équilibre.')
        nivel = nivel or 'orientacao'

    # --- escolha do plano
    pontos2, motivos = 0, []
    if interesse.startswith('Sim'):
        pontos2 += 3; motivos.append('Você demonstrou interesse em avaliar terapia hormonal ou tratamento para controle de peso, o que exige acompanhamento médico.')
    elif interesse.startswith('Talvez'):
        pontos2 += 1
    if impacto >= 4 and len(sintomas) >= 5:
        pontos2 += 2; motivos.append(f'Você relatou {len(sintomas)} sintomas com impacto alto na rotina ({impacto}/5). Um acompanhamento mais próximo tende a trazer resultados mais rápidos.')
    if 'Terapia hormonal' in tratamentos:
        pontos2 += 2; motivos.append('Você já utiliza terapia hormonal e se beneficiaria de acompanhamento médico contínuo.')
    if pessoal or nivel:
        pontos2 += 1
        if pessoal:
            motivos.append('Seu histórico de saúde pede um olhar profissional individualizado.')
    if 'Ganho de peso' in sintomas and 'Controle de peso' in objetivos:
        pontos2 += 1

    plano = 2 if pontos2 >= 3 else 1
    if plano == 1:
        motivos = [
            f'Suas principais necessidades ({", ".join(necessidades[:3]).lower()}) podem ser bem apoiadas com suplementação de base e acompanhamento mensal.',
            ('Antes de começar, siga a orientação de segurança indicada acima: o kit só é liberado após validação profissional.'
             if nivel else 'Você não relatou sinais que exijam acompanhamento médico imediato.'),
            'Você poderá reavaliar seu kit todo mês e migrar para o acompanhamento especializado quando quiser.',
        ]
    return {
        'plano_recomendado': plano,
        'motivos': motivos,
        'necessidades': necessidades,
        'alertas': alertas,
        'nivel_alerta': nivel,
        'indice_bem_estar': indice,
        'sintomas': sintomas,
    }


# ----------------------------------------------------------------- planos ----

PERIODOS_PLANO1 = [
    {'meses': 1, 'nome': 'Mensal', 'valor': Decimal('229')},
    {'meses': 3, 'nome': 'Trimestral', 'valor': Decimal('199')},
    {'meses': 6, 'nome': 'Semestral', 'valor': Decimal('179')},
    {'meses': 12, 'nome': 'Anual', 'valor': Decimal('149')},
]

BASE_PLANO2 = Decimal('289')
SERVICOS_PLANO2 = [
    {'id': 'medica', 'nome': 'Consulta médica mensal', 'desc': 'Ginecologista ou endocrinologista especializada em climatério', 'valor': Decimal('240')},
    {'id': 'hormonal', 'nome': 'Avaliação para terapia hormonal', 'desc': 'Análise de exames e indicação médica individual', 'valor': Decimal('160')},
    {'id': 'glp1', 'nome': 'Avaliação para GLP-1', 'desc': 'Somente quando houver indicação médica', 'valor': Decimal('190')},
    {'id': 'nutri', 'nome': 'Nutricionista', 'desc': 'Plano alimentar e ajustes mensais', 'valor': Decimal('130')},
    {'id': 'psico', 'nome': 'Psicoterapia', 'desc': 'Duas sessões online por mês', 'valor': Decimal('220')},
    {'id': 'kit', 'nome': 'Kit de suplementação', 'desc': 'O mesmo kit do Plano 1, entregue todo mês', 'valor': Decimal('119')},
]


def valor_plano1(meses):
    for p in PERIODOS_PLANO1:
        if p['meses'] == int(meses):
            return p
    return PERIODOS_PLANO1[-1]


def valor_plano2(ids):
    total = BASE_PLANO2
    escolhidos = [s for s in SERVICOS_PLANO2 if s['id'] in ids]
    for s in escolhidos:
        total += s['valor']
    return total, escolhidos


# ---------------------------------------------------------- acompanhamento ---

PERGUNTAS_FEEDBACK = [
    {'id': 'geral', 'texto': 'De forma geral, como você está se sentindo desde que começou o kit?',
     'opcoes': ['Muito melhor', 'Um pouco melhor', 'Igual', 'Pior']},
    {'id': 'energia', 'texto': 'Sua energia e disposição durante o dia', 'opcoes': ['Melhorou', 'Igual', 'Piorou']},
    {'id': 'sono', 'texto': 'A qualidade do seu sono', 'opcoes': ['Melhorou', 'Igual', 'Piorou']},
    {'id': 'humor', 'texto': 'Seu humor e equilíbrio emocional', 'opcoes': ['Melhorou', 'Igual', 'Piorou']},
    {'id': 'articulacoes', 'texto': 'Dores articulares e musculares', 'opcoes': ['Melhorou', 'Igual', 'Piorou']},
    {'id': 'regularidade', 'texto': 'Com que frequência você tomou o kit?',
     'opcoes': ['Todos os dias', 'Quase todos os dias', 'Esqueci com frequência']},
    {'id': 'efeitos', 'texto': 'Sentiu algum desconforto?',
     'opcoes': ['Nenhum', 'Desconforto gástrico leve', 'Gosto residual de peixe', 'Outro']},
]


def analisar_feedback(r, produtos):
    pontos = {'Muito melhor': 3, 'Um pouco melhor': 2, 'Igual': 0, 'Pior': -3,
              'Melhorou': 1, 'Piorou': -1}
    nota = sum(pontos.get(r.get(k, ''), 0) for k in ['geral', 'energia', 'sono', 'humor', 'articulacoes'])
    nota_100 = max(0, min(100, 50 + nota * 8))
    efeitos = r.get('efeitos', 'Nenhum')
    regular = r.get('regularidade', 'Todos os dias')

    ajustes = []
    if nota >= 3 and r.get('geral') != 'Pior':
        resultado = 'positivo'
        resumo = ('Seu feedback mostra evolução em relação à sua avaliação anterior. A composição atual está funcionando '
                  'para você, então vamos mantê-la no próximo ciclo.')
        for p in produtos:
            ajustes.append({'produto': p.nome, 'acao': 'Mantido', 'detalhe': f'{p.dosagem} · {p.modo_uso}'})
        if efeitos == 'Gosto residual de peixe':
            ajustes[-1] = {'produto': 'Ômega 3', 'acao': 'Pequeno ajuste',
                           'detalhe': 'Passar a tomar junto da refeição principal e manter as cápsulas na geladeira.'}
        encaminhar = False
    else:
        resultado = 'negativo'
        resumo = ('Ainda não percebemos a evolução esperada em relação às necessidades que você relatou. Sugerimos '
                  'uma nova forma de uso para o próximo kit, que só será aplicada após validação da nutricionista '
                  'responsável. Também recomendamos uma conversa com um profissional.')
        ajustes = [
            {'produto': 'Vitamina D', 'acao': 'Ajuste sugerido',
             'detalhe': 'Tomar no almoço, junto de uma fonte de gordura boa, para melhorar a absorção. Recomendamos dosar a vitamina D no sangue.'},
            {'produto': 'Ômega 3', 'acao': 'Ajuste sugerido',
             'detalhe': 'Dividir em duas tomadas (almoço e jantar) para reduzir desconfortos e manter constância.'},
        ]
        encaminhar = True
    if regular == 'Esqueci com frequência':
        ajustes.append({'produto': 'Rotina', 'acao': 'Lembrete', 'detalhe': 'Ativamos lembretes diários no horário do almoço.'})
    return {'nota': nota_100, 'resultado': resultado, 'resumo': resumo, 'ajustes': ajustes, 'encaminhar': encaminhar}


# ---------------------------------------------------------------- entregas ---

def datas_entrega(qtd=6):
    """Próximos dias úteis a partir de 3 dias."""
    dias, d = [], date.today() + timedelta(days=3)
    while len(dias) < qtd:
        if d.weekday() < 5:
            dias.append(d)
        d += timedelta(days=1)
    return dias
