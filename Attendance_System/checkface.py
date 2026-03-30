import cv2
import csv
import os
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import threading

def is_already_present(id, attendance_file):
    if not os.path.exists(attendance_file):
        return False
    with open(attendance_file, 'r') as file:
        reader = csv.reader(file)
        for row in reader:
            if row[0] == str(id):
                return True
    return False

def save_attendance(id, name, dept, email, date_str, time_str, attendance_file):
    with open(attendance_file, 'a', newline='') as file:
        writer = csv.writer(file)
        writer.writerow([id, name, dept, email, date_str, time_str])

def send_email(to_email, subject, body):
    sender_email = "perumpatayans@gmail.com"
    sender_password = "lvxw mskz zufs adit"

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, to_email, msg.as_string())
        server.quit()
        print("Email sent successfully")
    except Exception as e:
        print("Error:", str(e))

def send_email_async(to_email, subject, body):
    thread = threading.Thread(target=send_email, args=(to_email, subject, body))
    thread.start()

recognizer = cv2.face.LBPHFaceRecognizer_create()
if not os.path.exists('trainer/trainer.yml'):
    messagebox.showerror("ERROR !...", "TRAINER YML CAN'T BE FOUND")
    exit(0)
recognizer.read('trainer/trainer.yml')

cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
face_cascade = cv2.CascadeClassifier(cascade_path)
cap = cv2.VideoCapture(0)
id_to_info = {}
with open('student_info.csv', 'r') as file:
    reader = csv.DictReader(file)
    for row in reader:
        id_to_info[int(row['id'])] = (row['name'], row['department'], row['email'])

attendance_file = 'attendance.csv'
if not os.path.exists(attendance_file):
    with open(attendance_file, 'w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['RegNo', 'Name', 'Department', 'Email', 'Date', 'Time'])

while True:
    ret, frame = cap.read()
    if not ret:
        continue
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)
    for (x, y, w, h) in faces:
        id, confidence = recognizer.predict(gray[y:y + h, x:x + w])
        if confidence < 70:
            name, dept, email = id_to_info.get(id, ("unknown", "unknown", "unknown"))
            regno = f"STUDENT.ID : {id}"
            lname = f"NAME : {name}"
            ldept = f"DEPARTMENT : {dept}"
            cv2.putText(frame, str(regno), (x, y - 80), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(frame, str(lname), (x, y - 54), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.putText(frame, str(ldept), (x, y - 27), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            if not is_already_present(id, attendance_file):
                now = datetime.now()
                date_str = now.strftime('%Y-%m-%d')
                time_str = now.strftime('%H:%M:%S')
                save_attendance(id, name, dept, email, date_str, time_str, attendance_file)
                subject = "Attendance Notification"
                body = f"Dear {name},\n\nYou have been marked present on {date_str} at {time_str}.\n\nBest regards,\nMUTHUKUMAR"
                send_email_async(email, subject, body)
        else:
            label = "UNKNOWN"
            cv2.putText(frame, str(label), (x, y - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imshow('FACE RECOGNITION', frame)

    k = cv2.waitKey(100) & 0xff
    if k == 113:
        break

cap.release()
cv2.destroyAllWindows()
print("PROGRAM COMPLETED SUCCESSFULLY.....")
