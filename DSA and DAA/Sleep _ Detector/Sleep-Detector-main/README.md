# Real-Time Sleep Detection System using Flask, OpenCV, and Mediapipe

## Overview
The **Real-Time Sleep Detection System** is an AI-powered application that detects whether a person is **sleeping or awake** using their **web camera feed**.  
It combines **computer vision** and **facial landmark detection** to monitor the user’s eye state in real-time.  

Built with:
- **Python (Flask)** for the backend server and video streaming
- **OpenCV** for real-time frame capture and display
- **Mediapipe** for efficient and accurate face and eye landmark tracking
- **Deque (Double-Ended Queue)** as an advanced data structure to store and smooth eye aspect ratio (EAR) values

This project demonstrates how computer vision and machine learning can be integrated into web applications for **human behavior analysis** and **alertness detection**.

---

## Key Features
- Real-time detection of **Awake** or **Sleeping** state  
- Live webcam feed rendered on a **web browser**  
- Accurate and fast **eye aspect ratio (EAR)** detection using **Mediapipe Face Mesh**  
- Uses **advanced data structures (deque)** for real-time rolling average calculation  
- Works on **Windows, macOS, and Linux**  
- Lightweight — no heavy deep learning models required  
- Built with **Flask**, making it easily extensible for full-stack AI applications  

---

## How It Works

### 1 Face Detection
The application uses **Mediapipe’s Face Mesh** solution to detect 468 facial landmarks in each frame from the webcam.

### 2 Eye Landmark Extraction
Specific indices of the landmarks corresponding to the left and right eyes are extracted.

### 3 Eye Aspect Ratio (EAR)
The **Eye Aspect Ratio (EAR)** measures the vertical to horizontal distance of the eyes.

\[
EAR = \frac{||p_2 - p_6|| + ||p_3 - p_5||}{2 ||p_1 - p_4||}
\]

If EAR drops below a certain threshold (e.g., **0.25**) for several consecutive frames, the user is considered **Sleeping**.

### 4 Sliding Window Averaging
A **deque** is used to store the most recent EAR values to smooth predictions and avoid flickering between awake/sleep states.

### 5 Real-Time Feedback
The result (**“Awake”** or **“Sleeping”**) is displayed as text on the video stream in the browser.

---

## Algorithm Flow
1. Capture a frame from webcam  
2. Convert the frame to RGB for Mediapipe processing  
3. Detect facial landmarks  
4. Extract eye coordinates and compute EAR  
5. Update the deque with the latest EAR  
6. Compute rolling average of EAR  
7. Determine sleep state  
8. Display status in the live video feed  

---

## Technologies Used
| Component | Technology |
|------------|-------------|
| Backend Framework | Flask |
| Computer Vision | OpenCV |
| Facial Landmarks | Mediapipe Face Mesh |
| Data Structure | Deque (`collections.deque`) |
| Programming Language | Python |
| Frontend | HTML5, CSS3 |

---
## ⏱ Complexity Analysis
| Operation | Time Complexity | Space Complexity | Explanation |
|------------|----------------|------------------|-------------|
| Face Detection (per frame) | O(n²) | O(1) | Mediapipe processes n×n pixel frames |
| Landmark Extraction | O(k) | O(k) | k = number of face landmarks (constant) |
| EAR Calculation | O(1) | O(1) | Small constant operations |
| Deque Update | O(1) | O(1) | Efficient append/pop |
| **Overall Per Frame** | **O(n²)** | **O(1)** | Dominated by facial detection |

---

## Installation Guide

### Prerequisites
- Python **3.9–3.12** (MediaPipe 0.10.21, which this project needs, has no build for 3.13)
- A working **webcam**

### Setup
```bash
git clone https://github.com/Pranava-M/DSA-and-DAA.git
cd "DSA-and-DAA/DSA and DAA/Sleep _ Detector/Sleep-Detector-main"
pip install -r requirements.txt
cd sleep_detector
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

MediaPipe is pinned to 0.10.21 because version 0.10.30 removed the `mp.solutions` Face Mesh API this project uses.
