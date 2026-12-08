from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('plataforma.urls')),
    # Projeto demonstrativo: o próprio Django serve as fotos (mockups e uploads da comunidade),
    # inclusive em produção, para não depender de um storage externo.
    re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
]
