from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def get(d, k):
    if isinstance(d, dict):
        return d.get(k)
    return None


@register.filter
def contem(lista, valor):
    return valor in (lista or [])


@register.filter
def brl(v):
    try:
        v = float(v)
    except (TypeError, ValueError):
        return v
    s = f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return s[:-3] if s.endswith(',00') else s


@register.filter
def curtiu(obj, user):
    return any(u.pk == user.pk for u in obj.curtidas.all())


@register.filter
def raizes(comentarios):
    return [c for c in comentarios.all() if c.parent_id is None]


@register.filter
def tempo(dt):
    if not dt:
        return ''
    diff = timezone.now() - dt
    s = int(diff.total_seconds())
    if s < 60:
        return 'agora'
    if s < 3600:
        return f'há {s // 60} min'
    if s < 86400:
        return f'há {s // 3600} h'
    d = s // 86400
    if d == 1:
        return 'ontem'
    if d < 30:
        return f'há {d} dias'
    return dt.strftime('%d/%m/%Y')


@register.inclusion_tag('componentes/avatar.html')
def avatar(perfil, tamanho=40):
    return {'p': perfil, 't': tamanho}


@register.inclusion_tag('componentes/produto_visual.html')
def produto_visual(produto, tamanho='md'):
    return {'p': produto, 'tamanho': tamanho}


