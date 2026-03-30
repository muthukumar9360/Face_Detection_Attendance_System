import cv2
import os
import pygame
import time

if not os.path.exists('smile_images'):
    os.makedirs('smile_images')

pygame.mixer.init()
sound = pygame.mixer.Sound('COMCell_Iphone camera (ID 0448)_BSB.wav')

face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
smile_cascade = cv2.CascadeClassifier('haarcascade_smile.xml')

cap = cv2.VideoCapture(0)
count = 0
last_capture_time = 0
capture_delay = 2

while True:
    ret, frame = cap.read()
    if not ret:
        break

    img = frame.copy()
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    cv2.putText(frame, 'PLEASE FACE YOUR HEAD STRAIGHT', (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(frame, 'SMILE TO CAPTURE SELFIE', (20, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)

    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        roi_gray = gray[y:y + h, x:x + w]
        roi_color = frame[y:y + h, x:x + w]

        smiles = smile_cascade.detectMultiScale(
            roi_gray,
            scaleFactor=1.8,
            minNeighbors=35,
            minSize=(50, 25)
        )

        for (sx, sy, sw, sh) in smiles:
            current_time = time.time()
            if current_time - last_capture_time >= capture_delay:
                cv2.rectangle(roi_color, (sx, sy), (sx + sw, sy + sh), (255, 0, 0), 2)
                filename = os.path.join('smile_images', f'smile_{count}.jpg')
                cv2.imwrite(filename, img)
                print(f"✅ SELFIE CAPTURED: {filename}")
                sound.play()
                count += 1
                last_capture_time = current_time
            break

    cv2.imshow('Smile Detector', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        print("\n\n👋 PROGRAM FINISHED")
        break

cap.release()
cv2.destroyAllWindows()
