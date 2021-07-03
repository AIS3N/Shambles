from django.shortcuts import render
from web.azure import Azure
from .models import StatsDataset, StatsModel, StatsShambles

# Create your views here.

def index(request):
    stats = StatsDataset.objects.all()
    last_stats = StatsDataset.objects.latest('date')
    context = {
        "stats": stats,
        "last_stats": last_stats,
    }
    return render(request, 'dashboard/index.html', context)