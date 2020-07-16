from keras.preprocessing.image import load_img
from keras.preprocessing.image import img_to_array

# from keras.applications.vgg16 import preprocess_input
# from keras.applications.vgg16 import decode_predictions
# from keras.applications.vgg16 import VGG16

from keras.applications.resnet50 import ResNet50
from keras.applications.resnet50 import preprocess_input
from keras.applications.imagenet_utils import decode_predictions
import numpy as np
import cv2
import random
import time

import tensorflow as tf
from imageai.Prediction.Custom import CustomImagePrediction

def check_spider(model, image):
    image = cv2.resize(image, (224, 224))
    #image = load_img('test.png', target_size=(224, 224))
    image = img_to_array(image)
    image = image.reshape((1, image.shape[0], image.shape[1], image.shape[2]))
    image = preprocess_input(image)
    yhat = model.predict(image)
    label = decode_predictions(yhat, top=30)
    first_fives = np.array(label[0])
    first_fives = first_fives[:30, [1]]
    spiders = ["tarantula", "spider"]
    if any(spider in str(first_fives) for spider in spiders):
        return True
    return False

def get_images_from_video(image, type_name):
    nbr = random.randint(1, 64)
    if nbr == 1:
        ts = int(time.time())
        cv2.imwrite('./media/new_images/'+type_name+'_'+str(ts)+'.jpg', image)

def check_snake(model, image):
    predictions, probabilities = model.predictImage(image, input_type="array")
    print(predictions)
    print(probabilities)
    print("--------")
    if "Snake" in predictions and probabilities[0] >= 80:
        return True
    return False

def check_fire(model, image):
    predictions, probabilities = model.predictImage(image, input_type="array")
    print(predictions)
    print(probabilities)
    print("--------")
    if "Fire" in predictions and probabilities[0] >= 80:
        return True
    return False

def check_smoking(model, image):
    predictions, probabilities = model.predictImage(image, input_type="array")
    print(predictions)
    print(probabilities)
    print("--------")
    if "Smoking" in predictions and probabilities[0] >= 80:
        return True
    return False

#print(predictions , " : " , probabilities)


# model = ResNet50()
# image = load_img('test.png', target_size=(224, 224))
# image = img_to_array(image)
# image = image.reshape((1, image.shape[0], image.shape[1], image.shape[2]))
# image = preprocess_input(image)
# yhat = model.predict(image)
# label = decode_predictions(yhat, top=20)
# first_fives = np.array(label[0])
# first_fives = first_fives[:20, [1]]
# print(first_fives)
# spiders = ["tarantula", "spider"]
# if any(spider in str(first_fives) for spider in spiders):
#     print("spider found")
# else:
#     print("spider not found")