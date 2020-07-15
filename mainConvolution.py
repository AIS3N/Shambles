import pandas as pd
from pathlib import Path
import cv2
import glob
import shutil
import os
import tensorflow as tf
from skimage import feature
from tensorflow.keras import datasets, layers, models, optimizers, backend, utils, preprocessing, regularizers
import matplotlib.pyplot as plt
import numpy as np
import os

gpus = tf.config.experimental.list_physical_devices('GPU')
tf.config.experimental.set_memory_growth(gpus[0], True)

def res_net_block(layerStep, size, activationFunction, dropoutRate):
    layerList = layers.Conv2D(size, (3, 3), activation=activationFunction, padding="same")(layerStep)
    layerStep = layers.Conv2D(size, (3, 3), activation=None, padding="same")(layerStep)
    layerStep = layers.BatchNormalization()(layerStep)
    layerList = layers.BatchNormalization()(layerList)
    layerList = layers.Conv2D(size, (3, 3), activation=None, padding="same")(layerList)
    layerList = layers.BatchNormalization()(layerList)
    layerList = layers.add([layerList, layerStep])
    layerList = layers.Activation(activationFunction)(layerList)
    layerList = layers.MaxPooling2D((2, 2))(layerList)
    layerList = layers.Dropout(dropoutRate)(layerList)
    return layerList

def load_images(path, numPerLay):
    train_datagen = preprocessing.image.ImageDataGenerator (
        rescale=1. / 255,
        brightness_range=(0.2,0.8),
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        vertical_flip=True
    )
    X_train = train_datagen.flow_from_directory(
        'violence/Train',
        target_size=(150, 150),
        batch_size=32,
        class_mode='binary')

    X_test = train_datagen.flow_from_directory(
        'violence/Test',
        target_size=(150, 150),
        batch_size=32,
        class_mode='binary')

    print(X_train.class_indices)
    model = models.Sequential()
    model.add(layers.Conv2D(numPerLay, (3, 3), activation='relu', padding="same", kernel_regularizer=regularizers.l2(0.01),
                            input_shape=(150, 150, 3)))
    model.add(layers.MaxPooling2D((2, 2)))
    model.add(layers.Dropout(0.3))
    for i in range(0, 2):
        model.add(layers.Conv2D(numPerLay, (3, 3), padding="same", kernel_regularizer=regularizers.l2(0.01), activation='relu'))
        model.add(layers.MaxPooling2D((2, 2)))
        model.add(layers.Dropout(0.3))

    model.add(layers.Flatten())
    model.add(layers.Dense(64, activation='relu'))
    model.add(layers.BatchNormalization())
    model.add(layers.Dropout(0.3))
    model.add(layers.Dense(4, activation='softmax'))

    model.summary()

    opt = optimizers.Adam(
        learning_rate=0.0001
    )

    model.compile(optimizer=opt,
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])

    history = model.fit(X_train, epochs=30)
    test_loss, test_acc = model.evaluate(X_test, verbose=2)
    plt.plot(history.history['accuracy'], label='Accuracy')
    plt.xlabel('Epochs')
    plt.ylabel('Accuracy')
    plt.ylim([0.3, 1])
    plt.savefig("../graphs/newSizekern150With" + str(numPerLay) + "Layers.png")
    print("Testing for " + str(numPerLay) + " neurones per layer ...")
    model.save("violence/models/" + "CARAC MODEL" + ".h5")

    plt.clf()
    backend.clear_session()

load_images("../images/Train", 128)
load_images("../images/Train", 256)




