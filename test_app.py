"""Checks the app's rules with made-up face vectors, so no model or camera is needed.  python -m unittest"""
import io
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

from app import create_app
from faces import best_match


def person(n):
    vector = np.zeros(128, np.float32)
    vector[n] = 1
    return vector


class FakeFaces:
    """Reads the person number from the colour of the picture. 0 means nobody."""

    def read(self, image):
        n = int(round(float(image.mean()) / 10))
        return [([1, 2, 3, 4], person(n))] if n else []


def picture(n):
    return io.BytesIO(cv2.imencode(".png", np.full((20, 20, 3), n * 10, np.uint8))[1].tobytes()), "photo.png"


class AppTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.web = create_app(Path(self.folder.name) / "test.db", FakeFaces()).test_client()

    def tearDown(self):
        self.folder.cleanup()

    def enrol(self, n, name="Asha", roll="7", count=5, **headers):
        return self.web.post("/api/people", data={"name": name, "roll": roll, "photos": [picture(n) for _ in range(count)]}, headers=headers)

    def mark(self, n):
        return self.web.post("/api/mark", data={"photo": picture(n)}).json["faces"]

    def test_enrolled_person_is_marked_once(self):
        self.assertEqual(self.enrol(3).status_code, 201)
        self.assertEqual(self.mark(3)[0]["name"], "Asha")
        first = self.web.get("/api/today").json["people"][0]["time"]
        self.mark(3)
        self.assertEqual([p["time"] for p in self.web.get("/api/today").json["people"]], [first])
        self.assertIsNotNone(first)

    def test_stranger_and_empty_picture_mark_nobody(self):
        self.enrol(3)
        self.assertIsNone(self.mark(5)[0]["name"])
        self.assertEqual(self.mark(0), [])
        self.assertIsNone(self.web.get("/api/today").json["people"][0]["time"])

    def test_bad_enrolments_are_refused(self):
        self.enrol(3)
        self.assertIn("already enrolled", self.enrol(4).json["error"])
        self.assertIn("already enrolled as Asha", self.enrol(3, "Ravi", "8").json["error"])
        for bad in (self.enrol(4, "", "9"), self.enrol(4, "Ravi", "9", count=2), self.enrol(0, "Ravi", "9")):
            self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.web.post("/api/mark", data={"photo": (io.BytesIO(b"junk"), "x.png")}).status_code, 400)
        self.assertEqual(self.web.post("/api/mark").status_code, 400)

    def test_removing_a_person_removes_their_records(self):
        self.enrol(3)
        self.mark(3)
        self.assertEqual(self.web.delete("/api/people/7").status_code, 204)
        self.assertEqual(self.web.get("/api/today").json["people"], [])
        self.assertEqual(self.web.delete("/api/people/7").status_code, 404)

    def test_csv_lists_absentees_and_defuses_formulas(self):
        self.enrol(3, "=1+1")
        rows = self.web.get("/today.csv").get_data(as_text=True).splitlines()
        self.assertEqual(rows[1], "7,'=1+1,Absent,")

    def test_other_websites_cannot_post(self):
        self.assertEqual(self.enrol(3, **{"Sec-Fetch-Site": "cross-site"}).status_code, 403)

    def test_nobody_enrolled(self):
        self.assertIsNone(best_match(person(1), []))


if __name__ == "__main__":
    unittest.main()
