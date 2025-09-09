import cv2
from ultralytics import YOLO
import numpy as np
import pandas as pd
import os
import face_recognition
from matplotlib import pyplot as plt
from sklearn.svm import SVC
from sklearn.decomposition import PCA
from sklearn import metrics
import pickle
from keras_facenet import FaceNet
#from keras.models import load_model
#from PIL import Image

model = YOLO('best.pt')
embedder = FaceNet()
cap = cv2.VideoCapture(0)

def filePaths(directory):
    files = []
    for dirpath,_,filenames in os.walk(directory):
        for f in filenames:
            files.append(os.path.join(dirpath, f))
    return files

def one_hot(array):
    unique, inverse = np.unique(array, return_inverse=True)
    onehot = np.eye(unique.shape[0])[inverse]
    return onehot

labels = os.listdir('Class_Data')

with open('pca_model.pkl', 'rb') as f:
    pca = pickle.load(f)

with open('model.pkl', 'rb') as f:
    clf = pickle.load(f)

while True:
    success, frame = cap.read()
    results = model(frame)
    coords = results[0].boxes.xyxy.numpy()

    if coords.any() == None: continue
    
    b = np.array([coords[i].astype(int) for i in range(coords.shape[0])])

    face_images = np.array([cv2.resize(frame[i[1]:i[3], i[0]:i[2]], (128, 128)) for i in b])
    #face_images = [cv2.resize(crop, (128, 128)) for crop in crops]
    embedding_results = embedder.embeddings(face_images)

    X_pca=pca.transform(embedding_results)
    y_pred = clf.predict(X_pca)
    names = [labels[i] for i in y_pred]

    font = cv2.FONT_HERSHEY_SIMPLEX
    fontScale = 0.5
    color = (255, 0, 0) 
    thickness = 1
    for i in range(len(names)):
        org = (b[i, 0], b[i, 1])
        name = names[i]
        annotated_frame = cv2.putText(frame, name, org, font, fontScale, color, thickness, cv2.LINE_AA) 

    cv2.imshow("YOLOv8 Inference", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

