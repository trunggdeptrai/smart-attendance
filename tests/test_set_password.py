"""scripts/set_password.py: hỏi mật khẩu qua PowerShell trên Windows, dự phòng getpass (lỗi L05)."""
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("set_password", ROOT / "scripts" / "set_password.py")
sp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)


def test_windows_reads_password_from_powershell(monkeypatch):
    monkeypatch.setattr(sp.os, "name", "nt")
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, stdout="Mk@ 12ư\r\n")

    monkeypatch.setattr(sp.subprocess, "run", fake_run)
    monkeypatch.setattr(sp.getpass, "getpass", lambda *a: (_ for _ in ()).throw(AssertionError("không được dùng getpass")))
    assert sp.ask_password("Mat khau moi") == "Mk@ 12ư"
    assert calls[0][0] == "powershell" and "-AsSecureString" in calls[0][-1]


def test_falls_back_to_getpass_without_powershell(monkeypatch):
    monkeypatch.setattr(sp.os, "name", "nt")

    def boom(*a, **kw):
        raise OSError("không có powershell")

    monkeypatch.setattr(sp.subprocess, "run", boom)
    monkeypatch.setattr(sp.getpass, "getpass", lambda prompt: "abcd")
    assert sp.ask_password("Mat khau moi") == "abcd"
