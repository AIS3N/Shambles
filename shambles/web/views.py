from django.shortcuts import render, redirect
import cv2
from .models import Video, ImageQuestion, ImageFilter
from .forms import VideoForm, UploadFileForm
import numpy as np
#import pyaudio
import wave
import sys
import os
import time
import random
import argparse
from .functions import *
import shutil
import tensorflow as tf
import moviepy.editor as mpe
from django.http import HttpResponse, Http404
from django.conf import settings
from lxml import etree as ET
from .azure import Azure
import matplotlib.pyplot as plt
import tensorflow as tf
from object_detection.utils import label_map_util
from object_detection.utils import visualization_utils as viz_utils
import glob
from dashboard.models import StatsDataset, StatsModel, StatsShambles

MODEL_PATH = "/home/zmajev/TensorFlow/workspace/training/final_models/saved_model"

#load trained model
detect_fn = tf.saved_model.load(MODEL_PATH)


# mute Sound of clip
def muteSeq(clip, times):
    begin = 0
    end = clip.duration 
    for t in times:
       clip = clip.subfx(lambda c:c.volumex(0.2) , t, t + 0.1)
    return clip

def getTimes(clip):
    times = []
    seconds = 0
    for frames in clip.iter_frames():
        random_bit2 = random.getrandbits(1)
        random_boolean2 = bool(random_bit2)
        if random_boolean2:
            times.append(seconds)
        seconds += 0.03
    return times

# Downlaod a video
def download(request):
    video = Video.objects.get(pk=request.POST.get('video_id'))
    new_filter = ImageFilter(name=request.POST.get('filter_name'))
    new_filter.save()
    if os.path.exists(video.path):
        with open(video.path, 'rb') as fh:
            response = HttpResponse(fh.read(), content_type="application/vnd.ms-excel")
            response['Content-Disposition'] = 'inline; filename=' + os.path.basename(video.title)
            # Update stats
            if StatsShambles.objects.all().count() != 0:
                stats = StatsShambles.objects.latest('date')
                stats.downloads = stats.downloads + 1
                stats.save()
            return response
    raise Http404

# Get Boundix Box of object
def image_detection(image_np):
    height, width, channels = image_np.shape
    input_tensor = tf.convert_to_tensor(image_np) #Numpy img
    input_tensor = input_tensor[tf.newaxis, ...]
    detections = detect_fn(input_tensor)
    num_detections = int(detections.pop('num_detections'))
    detections = {key: value[0, :num_detections].numpy()
                   for key, value in detections.items()}
    boxes = detections['detection_boxes']
    box = tuple(boxes[0].tolist())
    ymin, xmin, ymax, xmax = box
    ymin = int(ymin*height)
    ymax = int(ymax*height)
    xmin = int(xmin*width)
    xmax = int(xmax*width)
    return (xmin, xmax, ymin, ymax)

# Create Xml with boundind box from user input
def createXML(box, blob_name):
    azure = Azure()

    # Get box coordinates 
    box = box.split(",")
    x = box[0:][::2]
    x = [int(item) for item in x]
    y = box[1:][::2]
    y = [int(item) for item in y]

    annotation = ET.Element("annotation")
    folder = ET.SubElement(annotation, "folder")

    ET.SubElement(annotation, "filename").text = blob_name
    ET.SubElement(annotation, "path").text = blob_name

    size = ET.SubElement(annotation, "size")
    ET.SubElement(size, "width").text = "416"
    ET.SubElement(size, "height").text = "416"
    ET.SubElement(size, "depth").text = "3"

    object_ = ET.SubElement(annotation, "object")
    ET.SubElement(object_, "name").text = "pistol"
    ET.SubElement(object_, "pose").text = "Unspecified"
    ET.SubElement(object_, "truncated").text = "0"
    ET.SubElement(object_, "difficult").text = "0"
    ET.SubElement(object_, "occluded").text = "0"

    bndbox = ET.SubElement(object_, "bdnbox")
    ET.SubElement(bndbox, "xmin").text = str(min(x))
    ET.SubElement(bndbox, "xmax").text = str(max(x))
    ET.SubElement(bndbox, "ymin").text = str(min(y))
    ET.SubElement(bndbox, "xmax").text = str(max(y))

    tree = ET.ElementTree(annotation)
    img_name = blob_name.split("/")
    img_name = img_name[-1]
    img_name = img_name.split('.')[0]
    tree.write("./media/xml/"+img_name+".xml", pretty_print=True)
    azure.add_to_annoted("./media/xml/"+img_name+".xml", blob_name)

# Get randoms images from video and send it to Azure
def get_images_from_video(image, type_name):
    azure = Azure()
    nbr = random.randint(1, 8)
    if nbr == 1:
        ts = int(time.time())
        cv2.imwrite('./media/new_images/'+type_name+'_'+str(ts)+'.jpg', image)
        azure.add_to_raw('./media/new_images/'+type_name+'_'+str(ts)+'.jpg', type_name+'_'+str(ts)+'.jpg')


def index(request):
    # Get Data from Azure
    azure = Azure()
    sample = random.sample(azure.get_raw_images(), k=4)
    sample_unique = random.sample(azure.get_label_images(), k=1)

    random_bit = random.getrandbits(1)
    random_boolean = bool(random_bit)
    all_videos = Video.objects.all()
    filters = ImageFilter.objects.all()
    questions = ImageQuestion.objects.all()
    random_qst = random.choice(questions)
    #images_filters = [elem for elem in images if elem.startswith(random_qst.image_filter.name)]
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            # Get Filter to apply and the way to apply
            filter_name = request.POST.get('select_filter')
            process = request.POST.get('select_process')

            if random_boolean:
                # Send Labelled images to Azure
                list_valid_images = request.POST.getlist('images_form')
                for img in list_valid_images:
                    azure.add_to_label(img)
            else:
                # Send Xml (annotations) of image to Azure
                createXML(request.POST.get('box'), request.POST.get('box_image'))
            
            # Get video uploaded by user
            title = request.FILES['file'].name
            capture = cv2.VideoCapture(request.FILES['file'].temporary_file_path())
            my_clip = mpe.VideoFileClip(request.FILES['file'].temporary_file_path())
            count = 0
            success, frame = capture.read()
            tracker = cv2.TrackerCSRT_create()
            bbox = (100*2, 100*2, 100*2, 100*2)
            ok = tracker.init(frame, bbox)

            # Blur single frame of video
            def blur(img):
                xmin, xmax, ymin, ymax = image_detection(img)
                frame = img.copy()
                get_images_from_video(frame, "gun")
                ok, bbox = tracker.update(frame)
                if ok:
                    blured = cv2.blur(frame,(int(frame.shape[0]*.05),int(frame.shape[0]*.05)))
                    bluredroi = blured[ymin:ymax, xmin:xmax]
                    frame[ymin:ymax, xmin:xmax] = bluredroi
                else:
                    print("Exit: Error")

                return frame

            old_clip = mpe.VideoFileClip(request.FILES['file'].temporary_file_path())
            # Apply blur function to each frame
            clip_edited = old_clip.fl_image(blur)
            ts = int(time.time())

            # Mute sequences option
            if process == "mute":
                clip_edited = muteSeq(clip_edited, getTimes(clip_edited))
            
            # Create new edited video
            clip_edited.write_videofile('./media/'+title.split(".")[0]+'_'+filter_name+'_'+process+str(ts)+'_edited.mp4')
            video = Video(title=title.split(".")[0]+'_'+filter_name+'_'+process+str(ts)+'_edited.mp4', path='./media/'+title.split(".")[0]+'_'+filter_name+'_'+process+str(ts)+'_edited.mp4', tag=filter_name)
            
            # Updates Stats
            if StatsShambles.objects.all().count() == 0:
                StatsShambles(download=0, upload=1).save()
            else:
                stats = StatsShambles.objects.latest()
                stats.uploads = stats.uploads + 1
                stats.save()
            video.save()

    else:
        form = UploadFileForm()
    context = {
        'form': form,
        'sample': sample,
        'sample_unique': sample_unique[0],
        'all_videos': all_videos,
        'qst': random_qst,
        'filters': filters,
        'random_boolean': random_boolean
    }
    return render(request, 'web/index.html', context)


def delete_video(request, video_id):
    Video.objects.get(pk=video_id).delete()
    return redirect('index')

def test(request):
    context = {}
    return render(request, 'web/test.html', context)