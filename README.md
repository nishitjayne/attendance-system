# Face Attendance

A webcam that takes the register. Enrol people once, then they walk up and are marked present.

Python, Flask, OpenCV and SQLite. Everything runs on your own computer, and no pictures leave it.

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:5000. The first start downloads two face models (about 40 MB) from OpenCV and checks them.

1. Type a name and roll number, then take five pictures.
2. Press **Start attendance**.
3. Press **Download CSV** for the day's list, absentees included.

## How it recognises people

OpenCV's YuNet model finds the face. Its SFace model turns the face into 128 numbers, and the closest enrolled person wins, but only if they are close enough. Anyone else is shown as "Not enrolled".

That limit matters. With the value OpenCV suggests for comparing two photos (0.363), 82 of 100 stranger photos were given somebody's name in my first test. The app uses 0.6.

`python measure.py` repeats the measurement on the public Olivetti faces. The limit was chosen by looking at scores from this dataset. On the 20 people scored separately:

| | Result |
|---|---|
| Enrolled people, 100 new photos | 100 named correctly |
| Strangers, 200 photos | 0 given a name |

These are tidy portrait photos. Expect a real classroom with poor light to do worse.

## Tests

```bash
python -m unittest
```

## Before using it for real

- **Ask first.** Face data is personal. The form has a box to confirm that the person agreed. Removing a person deletes their face data and attendance.
- **Photos are not kept,** only the numbers made from them. Those still identify people, so protect `attendance.db`.
- **A printed photo can fool it.** It does not check that the face is alive.
- **There is no login.** It listens only on your own computer. Do not put it on the internet as it is.
