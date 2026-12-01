"""Kiểm thử chế độ dùng thử: chỉ bật khi được cấu hình, dữ liệu mẫu không tạo trùng."""

import os
import sys
import tempfile
import unittest
from pathlib import Path

if not os.environ.get("SMART_ATTENDANCE_DATA_ROOT"):
    os.environ["SMART_ATTENDANCE_DATA_ROOT"] = tempfile.mkdtemp(prefix="sa_demo_test_")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import demo, paths  # noqa: E402
from db.database import get_classes, get_students  # noqa: E402


class DemoTests(unittest.TestCase):
    def test_off_unless_configured(self):
        os.environ.pop("SMART_ATTENDANCE_DEMO", None)
        self.assertFalse(demo.is_demo())
        os.environ["SMART_ATTENDANCE_DEMO"] = "1"
        try:
            self.assertTrue(demo.is_demo())
        finally:
            os.environ.pop("SMART_ATTENDANCE_DEMO", None)

    def test_seed_only_into_empty_database(self):
        assert paths.DATA_ROOT != paths.PROJECT_ROOT, "phải chạy trên dữ liệu tạm"
        if get_classes(active_only=False):
            self.assertFalse(demo.seed_demo_data())  # đã có lớp (bản sao dữ liệu) -> không thêm gì
            return
        self.assertTrue(demo.seed_demo_data())
        self.assertFalse(demo.seed_demo_data())
        names = [s.full_name for s in get_students()]
        self.assertEqual(sorted(names), sorted(demo.DEMO_STUDENTS))


if __name__ == "__main__":
    unittest.main(verbosity=2)
