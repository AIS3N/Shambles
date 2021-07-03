from django.db import models

# Create your models here.

class StatsDataset(models.Model):
    raw_images = models.IntegerField()
    label_images = models.IntegerField()
    annoted_images = models.IntegerField()
    date = models.DateField(auto_now=True)

class StatsModel(models.Model):
    accuracy = models.IntegerField()
    loss = models.IntegerField()
    date = models.DateField(auto_now=True)

class StatsShambles(models.Model):
    downloads = models.IntegerField()
    uploads = models.IntegerField()
    date = models.DateField(auto_now=True)
