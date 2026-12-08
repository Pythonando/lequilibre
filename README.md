# L’Équilibre · Woman Health Membership (demonstrativo)

Sistema demonstrativo da L’Équilibre para a Olimpíada de Empreendedorismo.
Não há bloqueios de acesso: qualquer pessoa navega por toda a jornada.

## Como rodar

```bash
uv sync                      # instala Django e Pillow
source .venv/bin/activate
python manage.py migrate
python manage.py popular     # cria integrantes, posts, comentários, conteúdos, consultas…
python manage.py runserver
```

Acesse http://127.0.0.1:8000

Para restaurar os dados de demonstração a qualquer momento: `python manage.py popular`.

## Deploy na Railway

Já está tudo pronto (`Dockerfile`, `railway.json`, `docker-entrypoint.sh`):

1. Suba esta pasta como raiz de um repositório no GitHub.
2. Na Railway: **New Project → Deploy from GitHub repo** → selecione o repositório.
3. Em **Settings → Networking → Generate Domain** para ganhar a URL pública.

Não precisa de variáveis de ambiente. No primeiro start o container cria o banco SQLite
e popula os dados de demonstração (~20 s). A cada novo deploy os dados voltam ao estado
inicial — ideal para apresentação (publicações feitas durante a demo somem no redeploy).

Testar o container localmente:
```bash
docker build -t lequilibre . && docker run -p 8000:8000 lequilibre
```

## Roteiro sugerido para a apresentação

1. **Página inicial** → apresentação, médicos embaixadores, kit e relatos.
2. **Começar** → triagem em 3 etapas (o botão *Preencher exemplo* responde automaticamente).
3. **Análise da IA** → tela de carregamento → resultado com plano indicado, motivos,
   necessidades, alertas de segurança e as fotos do kit que a pessoa vai receber.
   - Para ver o alerta, marque um sinal de alerta na etapa 3 (ex.: *Dor no peito*).
   - Para a indicação do Plano 2, responda *Sim* no interesse em avaliação médica.
4. **Planos** → Plano 1 (períodos 1/3/6/12 meses) e Plano 2 (valor calculado pelos serviços).
5. **Pagamento** (cartão, Pix ou boleto, simulados) → **Cadastro** → área da integrante.
6. **Área do Plano 1**: painel, kit (Personalize meu kit, entrega com datas, rastreio),
   comunidade (posts com foto, antes & depois, curtidas, comentários e respostas),
   conteúdos, acompanhamento (*Analisar meu kit* com resultado positivo ou negativo).
7. **Área do Plano 2**: consultas (agendar/cancelar), registros e orientações, evolução.

O botão **Modo demonstração** (canto inferior direito) troca de integrante na hora:
Mariana (Plano 1), Cláudia (Plano 2), Renata e Patrícia. Senha de todas: `demo1234`.
Admin do Django: `/admin` com `admin` / `admin`.

## Regras da “IA”

A recomendação é simulada por regras simples em `plataforma/logica.py`:
o kit é sempre o mesmo (Vitamina D + Ômega 3), o plano é escolhido pelas respostas,
e sinais de alerta geram orientação para procurar atendimento. A IA não diagnostica;
medicamentos, terapia hormonal e GLP-1 dependem sempre de um profissional habilitado.

Médicos, integrantes e relatos são fictícios. Fotos de pessoas: Unsplash.
