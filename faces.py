"""Finds faces and turns each one into 128 numbers that can be compared."""
import hashlib
import urllib.request
from pathlib import Path

import cv2
import numpy as np

MODELS = Path(__file__).parent / "models"
ZOO = "https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
FILES = {
    "face_detection_yunet_2023mar.onnx": ("face_detection_yunet/", "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"),
    "face_recognition_sface_2021dec.onnx": ("face_recognition_sface/", "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79"),
}
# Two photos scoring above this are the same person. OpenCV suggests 0.363 for comparing two photos, but against a
# whole class that gave most strangers a name. measure.py shows how 0.6 was chosen.
SAME_PERSON = 0.6


def download_models():
    MODELS.mkdir(exist_ok=True)
    for name, (folder, digest) in FILES.items():
        target = MODELS / name
        if target.exists():
            continue
        print(f"Downloading {name} ...")
        with urllib.request.urlopen(ZOO + folder + name, timeout=120) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"{name} did not match its checksum, so it was not saved")
        target.write_bytes(data)


class Faces:
    def __init__(self):
        download_models()
        detector, recogniser = (str(MODELS / name) for name in FILES)
        self.detector = cv2.FaceDetectorYN.create(detector, "", (320, 320), 0.8)
        self.recogniser = cv2.FaceRecognizerSF.create(recogniser, "")

    def read(self, image):
        """One (box, vector) pair for every face in a BGR image. Vectors have length 1."""
        height, width = image.shape[:2]
        self.detector.setInputSize((width, height))
        _, found = self.detector.detect(image)
        faces = []
        for row in found if found is not None else []:
            vector = self.recogniser.feature(self.recogniser.alignCrop(image, row)).flatten()
            faces.append(([int(n) for n in row[:4]], vector / np.linalg.norm(vector)))
        return faces


def best_match(vector, people):
    """people is a list of (roll, name, vectors). Returns the closest person, or None for a stranger."""
    scored = [(float(np.max(vectors @ vector)), roll, name) for roll, name, vectors in people]
    score, roll, name = max(scored, default=(0.0, None, None))
    return (roll, name) if score >= SAME_PERSON else None
