from django.shortcuts import render, redirect
import cv2
from .models import Video
from .forms import VideoForm, UploadFileForm
import numpy as np
import pyaudio
import wave
import sys
import os
import random
import argparse
from .functions import *
from keras.applications.resnet50 import ResNet50
# Create your views here.

def index(request):
    all_videos = Video.objects.all()
    images = os.listdir("./web/static/images")
    sample = random.sample(images, k=4)
    model = ResNet50()
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            frames = []
            filter_name = request.POST.get('select_filter')
            title = request.FILES['file'].name
            capture = cv2.VideoCapture(request.FILES['file'].temporary_file_path())
            print(capture)
            count = 0
            success = 1
            while success:
                success, img = capture.read()
                
                if img is not None and not check_spider(model, img):
                    frames.append(img)
                else:
                    print('--------------------')
                    print("check : "+str(count))
                    print("spider found")
                    print('--------------------')  
                # cv2.imwrite("frame%d.jpg" % count, img)
                count += 1
                if img is not None:
                    height, width, layers = img.shape
                    size = (width,height)
            
            print(size)
            #fourcc = cv2.VideoWriter_fourcc(*'MP4V')
            out = cv2.VideoWriter('./media/test.avi', 0, 30, size)
            for i in range(len(frames)):
                out.write(frames[i])
            out.release()
            os.popen("ffmpeg -i '{input}' -ac 2 -b:v 2000k -c:a aac -c:v libx264 -b:a 160k -vprofile high -bf 0 -strict experimental -f mp4 '{output}.mp4'".format(input = './media/test.avi', output = './media/test'))
            video = Video(title=title, path='./media/test.mp4', tag=filter_name)
            video.save()
        print('submit form')


    else:
        form = UploadFileForm()
    context = {
        'form': form,
        'images': images,
        'sample': sample,
        'all_videos': all_videos
    }
    return render(request, 'web/index.html', context)

def delete_video(request, video_id):
    Video.objects.get(pk=video_id).delete()
    return redirect('index')