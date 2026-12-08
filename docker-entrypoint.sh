#!/bin/sh
set -e
python manage.py migrate --noinput
# Popula os dados de demonstração na primeira vez (banco vazio).
python manage.py shell -c "from plataforma.models import Perfil; import sys; sys.exit(0 if Perfil.objects.exists() else 1)" \
  || python manage.py popular
exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 4 --timeout 60 --access-logfile -
