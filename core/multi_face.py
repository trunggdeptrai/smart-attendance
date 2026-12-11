"""Nhận diện nhiều khuôn mặt cùng lúc cho điểm danh tự động, không chặn camera.

Mã hóa 128D của dlib mất khoảng 0,3 giây/mặt và giữ GIL của Python, nên các mặt
được gửi sang tiến trình con chạy song song; luồng giao diện chỉ kiểm tra kết quả.
Mô hình và cách so khớp giữ nguyên (gọi đúng ``predict_face``).
"""

import os
import sys
import threading
import types
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

MAX_FACES = 4  # số khuôn mặt xử lý trong một lượt (ưu tiên mặt lớn, ở gần camera)
EMPTY_FRAMES_GRACE = 5  # số khung hình không thấy mặt trước khi xóa kết quả cũ
STABLE_ROUNDS = 2  # chỉ hiện tên khi cùng vị trí khớp cùng một học sinh ở ngần này lượt liên tiếp

_executor = None
_executor_lock = threading.Lock()


def _create_executor():
    workers = max(1, min(MAX_FACES, (os.cpu_count() or 2) // 2))
    try:
        return ProcessPoolExecutor(max_workers=workers)
    except Exception:  # môi trường không tạo được tiến trình con
        return ThreadPoolExecutor(max_workers=1)


def _submit(executor, fn, *args, **kwargs):
    """Gửi việc; tiến trình con mới (nếu có) chỉ nạp module cần thiết.

    Tiến trình con kiểu spawn của Windows chạy lại module __main__ của tiến trình cha;
    trong Streamlit đó có thể là app.py (đăng nhập, nạp sẵn, tạo thêm tiến trình...)
    nên tạm thay __main__ bằng module rỗng trong lúc tạo tiến trình.
    """
    if not isinstance(executor, ProcessPoolExecutor):
        return executor.submit(fn, *args, **kwargs)
    with _executor_lock:
        main = sys.modules.get("__main__")
        sys.modules["__main__"] = types.ModuleType("__main__")
        try:
            return executor.submit(fn, *args, **kwargs)
        finally:
            sys.modules["__main__"] = main


def shared_executor():
    global _executor
    with _executor_lock:
        if _executor is None:
            _executor = _create_executor()
        return _executor


def _warm_worker():
    """Chạy trong tiến trình con: nạp dlib và mô hình trước để lượt nhận diện đầu không phải chờ."""
    from core import face_recognizer
    try:
        face_recognizer.load_model()
    except FileNotFoundError:
        pass
    return True


def warm_up_workers():
    try:
        executor = shared_executor()
        workers = getattr(executor, "_max_workers", 1)
        for future in [_submit(executor, _warm_worker) for _ in range(workers)]:
            future.result(timeout=120)
    except Exception:  # không tạo được tiến trình con -> nhận diện bằng luồng như trước
        _fallback_to_threads()


def _fallback_to_threads():
    global _executor
    with _executor_lock:
        if not isinstance(_executor, ThreadPoolExecutor):
            _executor = ThreadPoolExecutor(max_workers=1)
        return _executor


def _unknown(error):
    return {"is_match": False, "display_code": "Unknown", "confidence": 1.0,
            "error": str(error), "error_type": type(error).__name__}


def match_box(box, results, tolerance=0.5):
    """Kết quả của khung gần ``box`` nhất (tâm lệch < tolerance × cạnh), hoặc None."""
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    best, best_dist = None, None
    for (rx, ry, rw, rh), prediction in results:
        dist = max(abs(rx + rw / 2 - cx), abs(ry + rh / 2 - cy))
        if dist < tolerance * max(w, rw) and (best_dist is None or dist < best_dist):
            best, best_dist = prediction, dist
    return best


class MultiFaceRecognizer:
    """Mỗi lượt: gửi tất cả khuôn mặt trong khung hình đi nhận diện song song;
    khi xong cả lượt thì trả kết quả mới và gửi ngay lượt tiếp theo."""

    def __init__(self, predict_fn, executor=None):
        self.predict_fn = predict_fn  # hàm cấp module (gửi được sang tiến trình con)
        self.executor = executor
        self.pending = []  # [(box, future)]
        self.results = []  # [(box, prediction)] của lượt gần nhất
        self.empty_frames = 0

    def _executor(self):
        return self.executor or shared_executor()

    def _collect(self):
        if not self.pending or not all(future.done() for _, future in self.pending):
            return False
        results = []
        for box, future in self.pending:
            try:
                results.append((box, future.result()))
            except Exception as error:  # tiến trình con lỗi: chuyển sang chạy bằng luồng
                if self.executor is None:
                    _fallback_to_threads()
                results.append((box, _unknown(error)))
        # Đếm số lượt liên tiếp cùng vị trí khớp cùng một mã ("streak") để giao diện
        # không hiện tên khi chỉ một khung hình lỡ khớp (người lạ bị nháy tên học sinh).
        stamped = []
        for box, prediction in results:
            prediction = dict(prediction)
            previous = match_box(box, self.results)
            code = prediction.get("display_code") if prediction.get("is_match") else None
            same = previous is not None and previous.get("is_match") and previous.get("display_code") == code
            prediction["streak"] = (previous.get("streak", 1) + 1 if same else 1) if code else 0
            stamped.append((box, prediction))
        self.pending, self.results = [], stamped
        return True

    def update(self, frame, faces, crop_fn, camera_index=None):
        """Trả về (danh sách (khung, kết quả) của lượt gần nhất, có_kết_quả_mới)."""
        is_new = self._collect()
        if not faces:
            self.empty_frames += 1
            if self.empty_frames >= EMPTY_FRAMES_GRACE:
                self.results = []
            return self.results, is_new
        self.empty_frames = 0
        if not self.pending:
            chosen = sorted(faces, key=lambda b: b[2] * b[3], reverse=True)[:MAX_FACES]
            kwargs = {} if camera_index is None else {"camera_index": camera_index}
            for box in chosen:
                crop = crop_fn(frame, box, padding_ratio=0.18)
                try:
                    future = _submit(self._executor(), self.predict_fn, crop, **kwargs)
                except Exception:
                    future = _fallback_to_threads().submit(self.predict_fn, crop, **kwargs)
                self.pending.append((tuple(box), future))
        return self.results, is_new
