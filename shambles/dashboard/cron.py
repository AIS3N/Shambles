from .models import StatsDataset, StatsModel, StatsShambles
from web.azure import Azure

def get_stats():
    azure = Azure()
    raw_images = azure.get_raw_images()
    label_images = azure.get_label_images()
    annoted_images = azure.get_annoted_images()
    StatsDataset(raw_images=raw_images.count(), label_images=label_images.count(), annoted_images=annoted_images.count())
    