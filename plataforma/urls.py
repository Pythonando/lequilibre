from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('beneficios/', views.beneficios, name='beneficios'),
    path('avaliacao/', views.avaliacao, name='avaliacao'),
    path('avaliacao/resultado/', views.resultado, name='resultado'),
    path('planos/', views.planos, name='planos'),
    path('pagamento/', views.pagamento, name='pagamento'),
    path('cadastro/', views.cadastro, name='cadastro'),
    path('entrar/', views.entrar, name='entrar'),
    path('sair/', views.sair, name='sair'),
    path('demo/entrar/<str:username>/', views.trocar_usuario, name='trocar_usuario'),

    path('app/', views.painel, name='painel'),
    path('app/kit/', views.kit, name='kit'),
    path('app/kit/personalizar/', views.kit_personalizar, name='kit_personalizar'),
    path('app/kit/entrega/', views.kit_entrega, name='kit_entrega'),
    path('app/pedidos/<int:pk>/', views.pedido, name='pedido'),
    path('app/pedidos/<int:pk>/avancar/', views.pedido_avancar, name='pedido_avancar'),
    path('app/comunidade/', views.comunidade, name='comunidade'),
    path('app/comunidade/publicar/', views.publicar, name='publicar'),
    path('app/comunidade/<int:pk>/curtir/', views.curtir_post, name='curtir_post'),
    path('app/comunidade/<int:pk>/comentar/', views.comentar, name='comentar'),
    path('app/comunidade/<int:pk>/excluir/', views.excluir_post, name='excluir_post'),
    path('app/comentarios/<int:pk>/curtir/', views.curtir_comentario, name='curtir_comentario'),
    path('app/conteudos/', views.conteudos, name='conteudos'),
    path('app/conteudos/<slug:slug>/', views.conteudo, name='conteudo'),
    path('app/acompanhamento/', views.acompanhamento, name='acompanhamento'),
    path('app/acompanhamento/<int:pk>/', views.feedback, name='feedback'),
    path('app/consultas/', views.consultas, name='consultas'),
    path('app/consultas/<int:pk>/cancelar/', views.cancelar_consulta, name='cancelar_consulta'),
    path('app/registros/', views.registros, name='registros'),
    path('app/evolucao/', views.evolucao, name='evolucao'),
    path('app/assinatura/', views.assinatura, name='assinatura'),
    path('app/perfil/avatar/', views.perfil_avatar, name='perfil_avatar'),
]
