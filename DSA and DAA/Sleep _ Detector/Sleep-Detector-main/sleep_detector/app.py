# Topic: Real-Time Sleep Detection using Flask, OpenCV, and Mediapipe
# Time Complexity: O(n²) per frame (dominated by face & landmark detection)
# Space Complexity: O(1)

from flask import Flask, render_template, Response
import cv2
import mediapipe as mp
import numpy as np
from collections import deque

app = Flask(__name__)
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(refine_landmarks=True)
Q = deque(maxlen=10)

def eye_aspect_ratio(landmarks, eye_indices):
    p = np.array([landmarks[i] for i in eye_indices])
    A = np.linalg.norm(p[1] - p[5])
    B = np.linalg.norm(p[2] - p[4])
    C = np.linalg.norm(p[0] - p[3])
    return (A + B) / (2.0 * C)

def gen_frames():
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_mesh.process(rgb)
        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                landmarks = np.array([(lm.x, lm.y) for lm in face_landmarks.landmark])
                h, w, _ = frame.shape
                landmarks = np.multiply(landmarks, [w, h]).astype(int)
                left_eye = [33, 160, 158, 133, 153, 144]
                right_eye = [362, 385, 387, 263, 373, 380]
                leftEAR = eye_aspect_ratio(landmarks, left_eye)
                rightEAR = eye_aspect_ratio(landmarks, right_eye)
                ear = (leftEAR + rightEAR) / 2.0
                Q.append(ear)
                avg_ear = np.mean(Q)
                status = "Sleeping" if avg_ear < 0.25 else "Awake"
                color = (0, 0, 255) if status == "Sleeping" else (0, 255, 0)
                cv2.putText(frame, status, (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, color, 3)
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    app.run(debug=False)
