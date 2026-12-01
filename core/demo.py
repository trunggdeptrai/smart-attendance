"""Chế độ dùng thử cho bản trực tuyến (Streamlit Cloud): dữ liệu mẫu, không dữ liệu thật.

Bật bằng mục Secrets trên máy chủ (không bật trên máy tính của lớp):

    [demo]
    enabled = true
    login_hint = "Tài khoản: demo · Mật khẩu: ..."

hoặc biến môi trường SMART_ATTENDANCE_DEMO=1.
"""

import os

DEMO_CLASS = "Lớp dùng thử"
DEMO_STUDENTS = [f"Học sinh mẫu {i}" for i in range(1, 6)]
BANNER = (
    "**BẢN DÙNG THỬ** – chỉ có dữ liệu mẫu. Không nhập họ tên, ảnh của học sinh thật. "
    "Ảnh khuôn mặt bạn thử đăng ký chỉ dùng để trình diễn và bị xóa khi máy chủ khởi động lại."
)


def _section():
    try:
        import streamlit as st

        return st.secrets.get("demo") or {}
    except Exception:  # không có secrets
        return {}


def is_demo():
    if os.environ.get("SMART_ATTENDANCE_DEMO") == "1":
        return True
    return bool(_section().get("enabled", False))


def login_hint():
    return str(_section().get("login_hint", "")).strip()


def seed_demo_data():
    """Tạo lớp và học sinh mẫu khi cơ sở dữ liệu chưa có lớp nào (gọi nhiều lần không tạo trùng)."""
    from db.database import create_class, create_student, get_classes

    if get_classes(active_only=False):
        return False
    class_id = create_class(DEMO_CLASS)
    for name in DEMO_STUDENTS:
        create_student(name, class_id)
    return True
