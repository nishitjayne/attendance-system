"""Measures recognition on the public Olivetti faces (40 people, 10 photos each).

The first 20 people show how far apart scores fall, which is how SAME_PERSON was chosen.
The other 20 are then scored with that fixed value: 10 enrolled, 10 strangers.
Needs scikit-learn:  pip install scikit-learn && python measure.py
"""
import cv2
import numpy as np
from sklearn.datasets import fetch_olivetti_faces

from faces import SAME_PERSON, Faces, best_match

data, faces = fetch_olivetti_faces(), Faces()


def vector(i):
    small = (data.images[i] * 255).astype(np.uint8)
    large = cv2.copyMakeBorder(cv2.resize(small, (256, 256), interpolation=cv2.INTER_CUBIC), 64, 64, 64, 64, cv2.BORDER_REPLICATE)
    return faces.read(cv2.cvtColor(large, cv2.COLOR_GRAY2BGR))[0][1]


photos = np.array([vector(i) for i in range(400)]).reshape(40, 10, 128)
own = [(photos[p, :5] @ q).max() for p in range(20) for q in photos[p, 5:]]
other = [(photos[p, :5] @ q).max() for p in range(20) for other in range(20) if other != p for q in photos[other]]
print(f"First 20 people: lowest score for the right person {min(own):.2f}, highest for a wrong one {max(other):.2f}")

right = wrong = fooled = 0
for enrolled, strangers in [(range(20, 30), range(30, 40)), (range(30, 40), range(20, 30))]:
    people = [(p, str(p), photos[p, :5]) for p in enrolled]
    for p in enrolled:
        for q in photos[p, 5:]:
            match = best_match(q, people)
            right += bool(match and match[0] == p)
            wrong += bool(match and match[0] != p)
    fooled += sum(best_match(q, people) is not None for p in strangers for q in photos[p])
print(f"Other 20 people at {SAME_PERSON}: {right} of 100 named correctly, {wrong} given a wrong name")
print(f"Strangers at {SAME_PERSON}: {fooled} of 200 photos given a name")
