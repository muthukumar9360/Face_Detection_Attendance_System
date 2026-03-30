import cv2
import csv
import os
import pygame
import time
import tkinter as tk
from tkinter import messagebox
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import threading

def initialize_csv_file():
    if not os.path.exists('student_info.csv'):
        with open('student_info.csv', 'w', newline='') as file:
            writer = csv.writer(file)
            writer.writerow(['id', 'name', 'department', 'email'])

def is_student_id_existing(student_id):
    with open('student_info.csv', 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row['id'] == student_id:
                return True
    return False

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

def start_capture(student_id, student_name, student_department, email):
    if is_student_id_existing(student_id):
        messagebox.showerror("ID Exists", f"Student ID {student_id} already exists in the records.")
        return
    try:
        pygame.mixer.init()
        sound = pygame.mixer.Sound('camera.wav')
    except Exception as e:
        print(f"ERROR INITIALIZING SOUND: {e}")
        return
    if not os.path.exists('face_data'):
        os.makedirs('face_data')
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("ERROR !...", "ERROR IN OPENING WEBCAM")
        return
    face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    sample_num = 0
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("ERROR : FAILED TO CAPTURE IMAGE")
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
                cv2.putText(frame, "FACE DETECTED", (x, y - 20), cv2.FONT_HERSHEY_DUPLEX, 0.5, (0, 255, 0), 1,
                            cv2.LINE_AA)
                cv2.putText(frame, str(sample_num), (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1,
                            cv2.LINE_AA)
                sample_num += 1
                cv2.imwrite(
                    f"face_data/student.{student_id}.{student_name}.{student_department}.{sample_num}.jpg",
                    gray[y:y + h, x:x + w])
                try:
                    sound.play()
                except:
                    pass
                time.sleep(0.1)

            if sample_num >= 200:
                break

            cv2.imshow("Face", frame)
            if cv2.waitKey(10) & 0xFF == ord('q') or sample_num >= 200:
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        with open('student_info.csv', 'a') as file:
            file.write(f"{student_id},{student_name},{student_department},{email}\n")
        subject="DATA SAVED SUCCESSFULLY"
        body = f"Dear {student_name},\n\nYour Data have been Saved Succesfully.\n\nSTUDENT ID : {student_id}\n\nSTUDENT DEPARTMENT : {student_department}\n\nBest regards,\nMUTHUKUMAR"
        send_email_async(email,subject,body)


def get_student_info():
    def on_submit():
        student_id = entry_id.get()
        student_name = entry_name.get()
        student_department = entry_department.get()
        email = entry_email.get()

        if not student_id or not student_name or not student_department or not email:
            messagebox.showerror("INPUT ERROR", "ALL FIELDS ARE REQUIRED...")
        else:
            root.destroy()
            start_capture(student_id, student_name, student_department, email)

    root = tk.Tk()
    root.title("STUDENT INFORMATION")
    root.geometry("430x270")

    font_size = ("Helvetica", 14)

    tk.Label(root, text="STUDENT ID   :", font=font_size).grid(row=0, column=0, padx=10, pady=10, sticky='e')
    tk.Label(root, text="STUDENT NAME :", font=font_size).grid(row=1, column=0, padx=10, pady=10, sticky='e')
    tk.Label(root, text="DEPARTMENT   :", font=font_size).grid(row=2, column=0, padx=10, pady=10, sticky='e')
    tk.Label(root, text="EMAIL        :", font=font_size).grid(row=3, column=0, padx=10, pady=10, sticky='e')

    entry_id = tk.Entry(root, font=font_size,justify='center')
    entry_name = tk.Entry(root, font=font_size,justify='center')
    entry_department = tk.Entry(root, font=font_size,justify='center')
    entry_email = tk.Entry(root, font=font_size,justify='center')

    entry_id.grid(row=0, column=1, padx=10, pady=10, sticky='we')
    entry_name.grid(row=1, column=1, padx=10, pady=10, sticky='we')
    entry_department.grid(row=2, column=1, padx=10, pady=10, sticky='we')
    entry_email.grid(row=3, column=1, padx=10, pady=10, sticky='we')

    submit_button = tk.Button(root, text="SUBMIT", command=on_submit, font=font_size)
    submit_button.grid(row=4, column=0, columnspan=2, pady=20)

    root.mainloop()


initialize_csv_file()
get_student_info()
print("\n\n\t\t...1st PROGRAM COMPLETED...")
