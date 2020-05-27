from django.shortcuts import render
import cv2
from .models import Video
from .forms import VideoForm, UploadFileForm
import numpy as np
import pyaudio
import wave
import sys
import os
import random

# Create your views here.

def index(request):
    print('test')
    images = os.listdir("./web/static/images")
    sample = random.sample(images, k=4)
    print(sample)
    if request.method == 'POST':
        print("a")
        print(request.POST.getlist('images_form'))
        print("b")
        exit
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            frames = []
            print("form is valid")
            print(request.FILES['file'])
            capture = cv2.VideoCapture(request.FILES['file'].temporary_file_path())
            print(capture)
            count = 0
            success = 1
            while success:
                success, img = capture.read()
                print("img")
                print(img)
                frames.append(img)
                # cv2.imwrite("frame%d.jpg" % count, img)
                # count += 1
                if img is not None:
                    height, width, layers = img.shape
                    size = (width,height)
            
            print(size)
            out = cv2.VideoWriter('./media/test.avi', 0, 30, size)
            for i in range(len(frames)):
                out.write(frames[i])
            out.release()
        print('submit form')


    else:
        form = UploadFileForm()
    context = {
        'form': form,
        'images': images,
        'sample': sample
    }
    return render(request, 'web/index.html', context)