from django.shortcuts import render, redirect
import cv2
from .models import Video, ImageQuestion, ImageFilter
from .forms import VideoForm, UploadFileForm
import numpy as np
import pyaudio
import wave
import sys
import os
import time
import random
import argparse
from .functions import *
from keras.applications.resnet50 import ResNet50
import shutil
import tensorflow as tf
from imageai.Prediction.Custom import CustomImagePrediction
# Create your views here.

def index(request):
    prediction = CustomImagePrediction()
    prediction.setModelTypeAsResNet()
    prediction.setModelPath("models/model_ex-010_acc-0.917352.h5")
    prediction.setJsonPath("models/model_ex-010_acc-0.917352.json")
    prediction.loadFullModel(num_objects=4)
    all_videos = Video.objects.all()
    filters = ImageFilter.objects.all()
    images = os.listdir("./media/new_images")
    questions = ImageQuestion.objects.all()
    print(questions)
    random_qst = random.choice(questions)
    print(random_qst.title)
    images_filters = [elem for elem in images if elem.startswith(random_qst.image_filter.name)]
    sample = random.sample(images_filters, k=4)
    print(sample)
    model = ResNet50()
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            frames = []
            filter_name = request.POST.get('select_filter')
            process = request.POST.get('select_process')
            list_valid_images = request.POST.getlist('images_form')
            print(list_valid_images)
            for img in list_valid_images:
                print(img)
                os.rename("media/new_images/"+img, "media/valid_images/"+img)
            title = request.FILES['file'].name
            capture = cv2.VideoCapture(request.FILES['file'].temporary_file_path())
            print(capture)
            count = 0
            success = 1
            while success:
                success, img = capture.read()
                if img is not None:
                    get_images_from_video(img, filter_name)
                    if filter_name == 'spider' and check_spider(model, img):
                        if process == "blur":
                            frames.append(cv2.GaussianBlur(img,(13,13),cv2.BORDER_DEFAULT))
                        print('--------------------')
                        print("check : "+str(count))
                        print("spider found")
                        print('--------------------')
                    if filter_name == 'snake' and check_snake(prediction, img):
                        if process == "blur":
                            frames.append(cv2.GaussianBlur(img,(13,13),cv2.BORDER_DEFAULT))
                        print('--------------------')
                        print("check : "+str(count))
                        print("snake found")
                        print('--------------------')  
                    else:
                        frames.append(img)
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
            ts = int(time.time())
            os.popen("ffmpeg -i '{input}' -ac 2 -b:v 2000k -c:a aac -c:v libx264 -b:a 160k -vprofile high -bf 0 -strict experimental -f mp4 '{output}.mp4'".format(input = './media/test.avi', output = './media/'+title.split(".")[0]+'_'+filter_name+'_'+process+str(ts)+'_edited'))
            video = Video(title=title.split(".")[0]+'_'+filter_name+'_'+process+str(ts)+'_edited.mp4', path='./media/'+title.split(".")[0]+'_'+filter_name+'_'+process+str(ts)+'_edited.mp4', tag=filter_name)
            video.save()
        print('submit form')


    else:
        form = UploadFileForm()
    context = {
        'form': form,
        'images': images,
        'sample': sample,
        'all_videos': all_videos,
        'qst': random_qst,
        'filters': filters
    }
    return render(request, 'web/index.html', context)

def delete_video(request, video_id):
    Video.objects.get(pk=video_id).delete()
    return redirect('index')
