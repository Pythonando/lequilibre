from .models import Perfil


def demo(request):
    ctx = {'demo_membros': Perfil.objects.select_related('user').filter(user__username__in=['mariana', 'claudia']).order_by('plano')}
    if request.user.is_authenticated:
        ctx['eu'] = Perfil.objects.filter(user=request.user).first()
    return ctx
