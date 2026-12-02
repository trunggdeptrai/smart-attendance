"""Đặt tài khoản đăng nhập cho Smart Attendance.

Cách dùng (trong thư mục dự án):
    python scripts/set_password.py
    python scripts/set_password.py --username admin --password-env TEN_BIEN
        (không hỏi: đọc mật khẩu từ biến môi trường TEN_BIEN - bộ cài setup/ dùng cách này)

Script hỏi tên đăng nhập và mật khẩu, rồi ghi chuỗi băm vào .streamlit/secrets.toml
(tệp này KHÔNG được đưa lên GitHub). Với Streamlit Cloud: chép 3 dòng [auth] in ra
màn hình vào mục Settings → Secrets của app.
"""

import argparse
import getpass
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.auth import hash_password  # noqa: E402

SECRETS = ROOT / ".streamlit" / "secrets.toml"


USERNAME_RE = re.compile(r"^[A-Za-z0-9_.@-]{1,64}$")

# Lệnh PowerShell hỏi mật khẩu (hiện dấu *) và in mật khẩu ra stdout để Python đọc qua ống dẫn.
_PS_ASK = ("[Console]::OutputEncoding = [Text.Encoding]::UTF8; "
           "$s = Read-Host '{prompt}' -AsSecureString; "
           "[Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))")


def ask_password(prompt):
    """Hỏi mật khẩu. Trên Windows dùng Read-Host của PowerShell: getpass của Python
    (msvcrt.getwch) không nhận phím trên một số máy/cửa sổ, nhất là khi chạy từ tệp .bat (lỗi L05)."""
    if os.name == "nt":
        try:
            r = subprocess.run(["powershell", "-NoProfile", "-Command", _PS_ASK.format(prompt=prompt)],
                               stdout=subprocess.PIPE, encoding="utf-8", timeout=600)
            if r.returncode == 0:
                return r.stdout.rstrip("\r\n")
        except (OSError, subprocess.SubprocessError):
            pass  # không có PowerShell → dùng getpass bên dưới
    return getpass.getpass(prompt + ": ")


def main():
    parser = argparse.ArgumentParser(description="Đặt tài khoản đăng nhập Smart Attendance.")
    parser.add_argument("--username", help="tên đăng nhập (bỏ trống: hỏi, mặc định admin)")
    parser.add_argument("--password-env", metavar="TEN_BIEN",
                        help="đọc mật khẩu từ biến môi trường này thay vì hỏi")
    args = parser.parse_args()

    if args.username is not None:
        username = args.username.strip() or "admin"
    else:
        username = input("Tên đăng nhập [admin]: ").strip() or "admin"
    if not USERNAME_RE.match(username):
        sys.exit("Tên đăng nhập chỉ gồm chữ không dấu, số và các ký tự _ . @ - (tối đa 64 ký tự).")

    if args.password_env:
        password = os.environ.get(args.password_env, "")
        if len(password) < 4:
            sys.exit("Mật khẩu quá ngắn (cần ít nhất 4 ký tự).")
    else:
        print("Gõ mật khẩu (mỗi phím hiện dấu *), Enter để xong. Nên TẮT bộ gõ tiếng Việt (Unikey/EVKey) khi gõ.")
        for _ in range(5):
            password = ask_password("Mat khau moi (it nhat 4 ky tu)")
            if len(password) < 4:
                print(f"Mật khẩu quá ngắn (mới gõ {len(password)} ký tự). Thử lại.")
            elif ask_password("Nhap lai mat khau") != password:
                print("Hai lần nhập không khớp. Thử lại.")
            else:
                break
        else:
            sys.exit("Chưa đặt được mật khẩu.")
    block = f'[auth]\nusername = "{username}"\npassword_hash = "{hash_password(password)}"\n'

    SECRETS.parent.mkdir(exist_ok=True)
    text = SECRETS.read_text(encoding="utf-8") if SECRETS.exists() else ""
    text = re.sub(r"\[auth\][^\[]*", "", text).strip()
    SECRETS.write_text((text + "\n\n" if text else "") + block, encoding="utf-8")
    print(f"Đã ghi {SECRETS}")
    if not args.password_env:
        print("\nNội dung cho Streamlit Cloud (Settings → Secrets):\n")
        print(block)


if __name__ == "__main__":
    main()
