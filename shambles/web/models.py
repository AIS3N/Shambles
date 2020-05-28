from django.db import models

# Create your models here.

class Video(models.Model):
    title = models.CharField(max_length=200)
    vid = models.FileField(upload_to='videos/', null=True, verbose_name="")
    path = models.CharField(max_length=20000, null=True)
    date = models.DateField(auto_now=True)
    tag = models.CharField(max_length=200, null=True)
    def __str__(self):
        return self.title + ": " + str(self.vid)

class ImageQuestion(models.Model):
    title = models.CharField(max_length=2000)
    contains = models.BooleanField()

