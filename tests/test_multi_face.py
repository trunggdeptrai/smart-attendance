"""Kiểm thử nhận diện nhiều khuôn mặt song song (core/multi_face.py)."""

import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.multi_face import MAX_FACES, MultiFaceRecognizer, match_box  # noqa: E402


def fake_predict(crop, camera_index=None):
    return {"is_match": True, "display_code": f"HS{int(crop[0, 0, 0])}", "confidence": 0.3}


def crop(frame, box, padding_ratio=0.18):
    x, y, w, h = box
    return frame[y:y + h, x:x + w].copy()


def wait_results(recognizer, frame, faces):
    for _ in range(200):
        results, is_new = recognizer.update(frame, faces, crop)
        if is_new:
            return results
        time.sleep(0.01)
    raise AssertionError("không nhận được kết quả")


class MultiFaceTests(unittest.TestCase):
    def test_each_face_gets_its_own_result(self):
        frame = np.zeros((200, 400, 3), np.uint8)
        frame[10:110, 10:110] = 1
        frame[10:110, 210:310] = 2
        faces = [(10, 10, 100, 100), (210, 10, 100, 100)]
        recognizer = MultiFaceRecognizer(fake_predict, executor=ThreadPoolExecutor(2))
        results = wait_results(recognizer, frame, faces)
        self.assertEqual(match_box((212, 12, 100, 100), results)["display_code"], "HS2")
        self.assertEqual(match_box((10, 10, 100, 100), results)["display_code"], "HS1")
        self.assertIsNone(match_box((150, 150, 40, 40), results))

    def test_streak_counts_consecutive_matches_at_same_place(self):
        # Một khung hình lỡ khớp (streak 1) chưa được hiện tên; khớp lại ở lượt sau mới đủ 2.
        answers = iter([True, False, True, True])

        def flaky(crop, camera_index=None):
            ok = next(answers)
            return {"is_match": ok, "display_code": "HS1" if ok else "Unknown", "confidence": 0.9}

        frame = np.zeros((200, 200, 3), np.uint8)
        faces = [(10, 10, 100, 100)]
        recognizer = MultiFaceRecognizer(flaky, executor=ThreadPoolExecutor(1))
        streaks = [wait_results(recognizer, frame, faces)[0][1]["streak"] for _ in range(4)]
        self.assertEqual(streaks, [1, 0, 1, 2])

    def test_limits_faces_and_clears_when_empty(self):
        frame = np.zeros((100, 1000, 3), np.uint8)
        faces = [(i * 100, 0, 50 + i, 50 + i) for i in range(MAX_FACES + 2)]
        recognizer = MultiFaceRecognizer(fake_predict, executor=ThreadPoolExecutor(2))
        self.assertEqual(len(wait_results(recognizer, frame, faces)), MAX_FACES)
        for _ in range(5):
            results, _ = recognizer.update(frame, [], crop)
        self.assertEqual(results, [])

    def test_worker_error_becomes_unknown(self):
        def broken(crop, camera_index=None):
            raise FileNotFoundError("chưa có mô hình")

        recognizer = MultiFaceRecognizer(broken, executor=ThreadPoolExecutor(1))
        frame = np.zeros((100, 100, 3), np.uint8)
        (_, prediction), = wait_results(recognizer, frame, [(0, 0, 50, 50)])
        self.assertFalse(prediction["is_match"])
        self.assertEqual(prediction["error_type"], "FileNotFoundError")


if __name__ == "__main__":
    unittest.main(verbosity=2)
