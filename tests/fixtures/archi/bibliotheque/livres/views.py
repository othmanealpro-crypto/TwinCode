from .models import Livre

def catalogue(request):
    return Livre.objects.all()
