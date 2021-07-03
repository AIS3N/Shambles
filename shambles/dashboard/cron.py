from .models import StatsDataset, StatsModel, StatsShambles
from web.azure import Azure

# Get Latest Stats of Data from Azure
def get_stats():
    azure = Azure()
    raw_images = azure.get_raw_images()
    label_images = azure.get_label_images()
    annoted_images = azure.get_annoted_images()
    StatsDataset(raw_images=len(raw_images), label_images=len(label_images), annoted_images=len(annoted_images)).save()
  