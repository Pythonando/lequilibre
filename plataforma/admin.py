from django.contrib import admin

from .models import (Avaliacao, Comentario, Consulta, Conteudo, Depoimento, Feedback, Pedido, Perfil, Post, Produto,
                     Profissional, Registro)

for m in [Avaliacao, Comentario, Consulta, Conteudo, Depoimento, Feedback, Pedido, Perfil, Post, Produto, Profissional, Registro]:
    admin.site.register(m)
