import cv2
import numpy as np
import os
import tkinter as tk
from tkinter import messagebox

path = 'face_data'
if not os.path.exists('face_data'):
    messagebox.showerror("ERROR!...","FACE DATA FOLDER CAN'T BE FOUND")
    exit(0)

recognizer = cv2.face.LBPHFaceRecognizer_create()
detector = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

def get_images_and_labels(path):
    image_paths = [os.path.join(path, f) for f in os.listdir(path) if f.endswith('.jpg') or f.endswith('.png')]
    faces = []
    ids = []
    names= []
    department=[]
    count = 0
    for image_path in image_paths:
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        face = detector.detectMultiScale(gray)
        id_name_dept = os.path.splitext(os.path.basename(image_path))[0].split(".")[1:4]
        id = int(id_name_dept[0])
        name = id_name_dept[1]
        dept = id_name_dept[2]
        for (x, y, w, h) in face:
            faces.append(gray[y:y + h,x:x + w])
            ids.append(id)
            names.append(name)
            department.append(dept)
            count += 1
            cv2.putText(img, str(count), (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.imshow("TRAINING ON IMAGE...", img)
            cv2.waitKey(1)
    return faces,ids

print("\n.....Training faces. It will take a few seconds. Wait .....")
faces,ids= get_images_and_labels(path)
recognizer.train(faces,np.array(ids))
if not os.path.exists('trainer'):
    os.makedirs('trainer')
recognizer.save('trainer/trainer.yml')
messagebox.showinfo("SUCCESS",".....FACE DATA TRAINED SUCCESSFULLY.....")
print("\n\n\t\t...PROGRAM COMPLETED...")
