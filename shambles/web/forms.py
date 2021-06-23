from django import forms
from .models import Video

class VideoForm(forms.ModelForm):
    class Meta:
        model= Video
        fields= ["title", "vid"]

class UploadFileForm(forms.Form):
    #title = forms.CharField(required=False, max_length=50, label='')
    file = forms.FileField(label='')