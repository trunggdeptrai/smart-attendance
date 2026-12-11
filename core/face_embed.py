"""Vector đặc trưng khuôn mặt bằng SFace (OpenCV Zoo, Apache-2.0, github.com/opencv/opencv_zoo).

Căn khuôn mặt theo 5 mốc (mắt, mũi, khóe miệng) của YuNet rồi mã hóa 128 chiều,
chuẩn hóa độ dài 1 (khoảng cách Euclid d = sqrt(2 - 2·cos)). Dùng chung cho
huấn luyện và nhận diện trực tiếp nên hai bước luôn mã hóa giống nhau.
Thay dlib từ 11/12/2026: dlib không tách được hai học sinh khác nhau trên dữ liệu thật.
"""

import threading
from pathlib import Path

import cv2
import numpy as np

from core.face_detect import _yunet

SFACE_PATH = Path(__file__).resolve().parent.parent / "assets" / "face_recognition_sface_2021dec.onnx"
ENCODER_NAME = "sface_2021dec"
_local = threading.local()  # FaceRecognizerSF không an toàn đa luồng


def _recognizer():
    recognizer = getattr(_local, "recognizer", None)
    if recognizer is None:
        if not SFACE_PATH.is_file():
            raise FileNotFoundError(f"Thiếu tệp mô hình {SFACE_PATH.name} trong thư mục assets.")
        recognizer = _local.recognizer = cv2.FaceRecognizerSF.create(str(SFACE_PATH), "")
    return recognizer


def face_row(image):
    """Hàng kết quả YuNet (khung + 5 mốc) của khuôn mặt lớn nhất trong ảnh, hoặc None."""
    detector = _yunet()
    if detector is None:
        raise FileNotFoundError("Thiếu bộ dò khuôn mặt YuNet (assets/face_detection_yunet_2023mar.onnx).")
    height, width = image.shape[:2]
    detector.setInputSize((width, height))
    _, rows = detector.detect(image)
    if rows is None or len(rows) == 0:
        return None
    return max(rows, key=lambda r: r[2] * r[3])


def yaw_from_row(row):
    """Độ lệch mũi so với trung điểm hai mắt, chia khoảng cách hai mắt: ~0 nhìn thẳng."""
    right_eye_x, left_eye_x, nose_x = float(row[4]), float(row[6]), float(row[8])
    return (nose_x - (right_eye_x + left_eye_x) / 2) / max(abs(left_eye_x - right_eye_x), 1.0)


def embed_face(image, max_yaw=None):
    """Trả về (vector 128 chiều độ dài 1 hoặc None, lý do từ chối)."""
    if image.ndim == 2:
        image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    row = face_row(image)
    if row is None:
        return None, "no_face"
    if max_yaw is not None and abs(yaw_from_row(row)) > max_yaw:
        return None, "turned_face"
    recognizer = _recognizer()
    feature = recognizer.feature(recognizer.alignCrop(image, row)).ravel().astype(np.float64)
    norm = float(np.linalg.norm(feature))
    if norm == 0.0:
        return None, "no_encoding"
    return feature / norm, ""
