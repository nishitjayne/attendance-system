# Attendance System — Facial Recognition

A contactless biometric attendance system using real-time facial recognition to automatically identify and log students — no physical contact or manual input required.

## Features

- **Real-time Face Recognition**: Identifies registered students live via webcam using OpenCV
- **Automated Record-Keeping**: Syncs directly with Excel via Pandas, cutting manual data-entry errors by ~90%
- **Optimised Frame Processing**: Maintains detection accuracy under varying lighting conditions
- **Zero-Touch Workflow**: Fully automated — detect, identify, log, and export with no human intervention

## Tech Stack

- **Python** — Core logic
- **OpenCV** — Real-time video capture and face detection
- **face_recognition** — Deep learning-based facial recognition
- **Pandas** — Data processing and Excel export
- **openpyxl** — Excel automation

## Setup

`ash
pip install opencv-python face_recognition pandas openpyxl
python attendance.py
`

## How It Works

1. Webcam captures live frames
2. OpenCV detects faces in each frame
3. face_recognition matches detected faces against the registered student database
4. Matched students are logged with timestamp into an Excel sheet via Pandas
5. Report is auto-saved at end of session

## Results

- ~90% reduction in manual data-entry errors
- Saves hours of administrative work per week
- Works across varying classroom lighting conditions
