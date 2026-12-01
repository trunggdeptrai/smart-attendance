import os
import threading
from pathlib import Path

import cv2

MAX_PROCESSING_WIDTH = 640
MIN_FACE_SIZE = (60, 60)

# Haar Cascade: chỉ dùng dự phòng khi thiếu tệp YuNet
cascade_path = os.path.join(cv2.data.haarcascades, 'haarcascade_frontalface_default.xml')
face_cascade = cv2.CascadeClassifier(cascade_path)

# YuNet (OpenCV Zoo, MIT, github.com/opencv/opencv_zoo): nhận được nhiều khuôn mặt
# cùng lúc và mặt nghiêng trái/phải, nhanh trên CPU.
YUNET_PATH = Path(__file__).resolve().parent.parent / "assets" / "face_detection_yunet_2023mar.onnx"
YUNET_SCORE_THRESHOLD = 0.75
_yunet_local = threading.local()  # mỗi luồng một bộ dò (FaceDetectorYN không an toàn đa luồng)


def _yunet():
    detector = getattr(_yunet_local, "detector", None)
    if detector is None and YUNET_PATH.is_file() and hasattr(cv2, "FaceDetectorYN"):
        detector = cv2.FaceDetectorYN.create(str(YUNET_PATH), "", (320, 320), YUNET_SCORE_THRESHOLD, 0.3, 50)
        _yunet_local.detector = detector
    return detector


def _yunet_boxes(detector, image, min_size):
    """Khung (x, y, w, h) vuông, cạnh = chiều cao YuNet, cùng tâm: khớp cách cắt
    của Haar mà ảnh huấn luyện đã dùng, để vector đặc trưng không bị lệch."""
    height, width = image.shape[:2]
    detector.setInputSize((width, height))
    _, rows = detector.detect(image)
    boxes = []
    for row in rows if rows is not None else []:
        x, y, w, h = (float(v) for v in row[:4])
        side = max(w, h)
        if side < min_size:
            continue
        cx, cy = x + w / 2, y + h / 2
        left, top = max(0.0, cx - side / 2), max(0.0, cy - side / 2)
        side = min(side, width - left, height - top)
        boxes.append((left, top, side, side))
    return boxes

def detect_faces(
    frame,
    processing_width=MAX_PROCESSING_WIDTH,
    return_gray=True,
):
    """
    Detect faces using OpenCV Haar Cascade.
    Haar Cascade is significantly faster on CPU than dlib HOG, preventing WebRTC frame drops and freezing.
    It is also much more robust to large/close-up faces where HOG often fails.
    Returns face locations in (x, y, w, h) format.
    """
    if frame is None or getattr(frame, "ndim", 0) < 2:
        return [], None

    height, width = frame.shape[:2]
    if height <= 0 or width <= 0:
        return [], None
    detector = _yunet()
    if detector is None and face_cascade.empty():
        raise FileNotFoundError(
            "Không tìm thấy mô hình Haar Cascade của OpenCV. "
            "Hãy cài lại opencv-python trong môi trường ảo."
        )
    
    processing_width = max(1, int(processing_width))
    scale = min(1.0, processing_width / width)
    
    if scale != 1.0:
        resized_width = max(1, int(width * scale))
        resized_height = max(1, int(height * scale))
        process_frame = cv2.resize(frame, (resized_width, resized_height))
    else:
        process_frame = frame

    if process_frame.ndim == 2:
        gray = process_frame
        process_frame = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    else:
        gray = cv2.cvtColor(process_frame, cv2.COLOR_BGR2GRAY)

    if detector is not None:
        faces = _yunet_boxes(detector, process_frame, MIN_FACE_SIZE[0] * scale)
    else:
        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=4,
            minSize=(
                max(1, int(round(MIN_FACE_SIZE[0] * scale))),
                max(1, int(round(MIN_FACE_SIZE[1] * scale))),
            ),
        )

    scaled_faces = []
    for (x, y, w, h) in faces:
        if scale != 1.0:
            orig_x = int(x / scale)
            orig_y = int(y / scale)
            orig_w = int(w / scale)
            orig_h = int(h / scale)
        else:
            orig_x, orig_y, orig_w, orig_h = int(x), int(y), int(w), int(h)
            
        scaled_faces.append((orig_x, orig_y, orig_w, orig_h))

    # Trái sang phải: thứ tự ổn định khi có nhiều học sinh
    scaled_faces.sort(key=lambda box: box[0])

    full_gray = None
    if return_gray:
        full_gray = gray if scale == 1.0 else (
            frame if frame.ndim == 2 else cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        )
    return scaled_faces, full_gray
