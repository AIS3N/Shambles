from django.shortcuts import render
from web.azure import Azure
from .models import StatsDataset, StatsModel, StatsShambles

# Create your views here.

def index(request):
    # azure = Azure()
    # raw_images = azure.get_raw_images()
    # label_images = azure.get_label_images()
    # annoted_images = azure.get_annoted_images()
    # StatsDataset(raw_images=len(raw_images), label_images=len(label_images), annoted_images=len(annoted_images)).save()
    stats = StatsDataset.objects.all()
    last_stats = StatsDataset.objects.earliest('date')
    last_stats_shambles = StatsShambles.objects.earliest('date')
    context = {
        "stats": stats,
        "last_stats": last_stats,
        "last_stats_shambles": last_stats_shambles,
    }
    return render(request, 'dashboard/index.html', context)