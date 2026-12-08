"""HTTP integration checks. Run ONLY against an isolated demo installation.

Usage: python tests/integration.py --base http://127.0.0.1:8088 --allow-demo-writes
Requires: requests. Creates clearly tagged fixtures; cleanup.php removes them.
"""
import argparse
import io
import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests

sys.stdout.reconfigure(encoding="utf-8")
parser = argparse.ArgumentParser()
parser.add_argument("--base", required=True)
parser.add_argument("--allow-demo-writes", action="store_true")
args = parser.parse_args()
if not args.allow_demo_writes:
    parser.error("This test writes fixtures. Supply --allow-demo-writes for an isolated database.")
BASE = args.base.rstrip("/") + "/index.php"
results = []


def check(name, condition):
    results.append({"name": name, "passed": bool(condition)})
    print(("PASS " if condition else "FAIL ") + name)
    if not condition:
        raise AssertionError(name)


def get(session, page, **params):
    return session.get(BASE, params={"page": page, **params}, timeout=20)


def token(session, page="dashboard", **params):
    response = get(session, page, **params)
    match = re.search(r'name="csrf" value="([a-f0-9]+)"', response.text)
    if not match:
        raise AssertionError("No CSRF token on " + page)
    return match.group(1)


def post(session, action, data=None, files=None, csrf=None, page="dashboard"):
    return session.post(BASE + "?page=" + page, data={"action": action, "csrf": csrf or token(session, "login" if action == "login" else "dashboard"), **(data or {})}, files=files, timeout=20)


def login(username):
    session = requests.Session()
    response = post(session, "login", {"username": username, "password": "123456a@A"}, page="login")
    check("Đăng nhập " + username, response.status_code == 200 and "page=dashboard" in response.url)
    return session


def response_id(response):
    return int(parse_qs(urlparse(response.url).query)["id"][0])


def upload(session, action, data, filename, content, mime="text/plain"):
    return post(session, action, data, files={"file": (filename, content, mime)})


try:
    guest = requests.Session()
    check("Khách phải đăng nhập", "page=login" in get(guest, "users").url)
    r = guest.post(BASE + "?page=login", data={"action": "login", "username": "teacher1", "password": "123456a@A"})
    check("Chặn POST thiếu CSRF", r.status_code == 403)
    r = post(guest, "login", {"username": "' OR 1=1 --", "password": "bad"}, page="login")
    check("Không đăng nhập bằng SQL injection", "chưa đúng" in r.text and "page=login" in r.url)
    teacher = login("teacher1")
    teacher2 = login("teacher2")
    student = login("student1")
    student2 = login("student2")
    check("Cookie HttpOnly/SameSite", any(c.has_nonstandard_attr("HttpOnly") and c.get_nonstandard_attr("SameSite") == "Lax" for c in teacher.cookies))
    r = get(teacher, "dashboard")
    check("Có CSP và nosniff", "default-src 'self'" in r.headers.get("Content-Security-Policy", "") and r.headers.get("X-Content-Type-Options") == "nosniff")
    check("Danh sách thành viên", all(x in get(student, "users").text for x in ["teacher1", "teacher2", "student1", "student2"]))
    for page in ["student-form", "assignment-new", "challenge-new", "submissions"]:
        check("Sinh viên bị chặn trang " + page, get(student, page, id=1).status_code == 403)
    data = {"username": "itest_student", "full_name": "ITEST Sinh Viên", "email": "itest_student@example.com", "phone": "0909990001", "password": "123456a@A"}
    r = post(student, "student_save", data)
    check("Chặn sinh viên tự tạo tài khoản", r.status_code == 403)
    r = post(teacher, "student_save", data)
    sid = response_id(r)
    check("Giáo viên tạo sinh viên", "ITEST Sinh Viên" in r.text)
    r = post(teacher, "student_save", data)
    check("Chặn tài khoản trùng", "đã được sử dụng" in r.text)
    data.update(id=sid, full_name="ITEST Đã Sửa", password="")
    r = post(teacher2, "student_save", data)
    check("Giáo viên thứ hai sửa sinh viên", "ITEST Đã Sửa" in r.text)
    r = post(teacher, "student_delete", {"id": 1})
    check("Không xóa được giáo viên", r.status_code == 403)
    r = post(teacher, "student_save", {**data, "id": 1})
    check("Không sửa giáo viên qua chức năng sinh viên", r.status_code == 403)
    r = post(student, "profile_save", {"email": "student1.updated@example.com", "phone": "0902000011", "username": "hacked", "full_name": "HACKED", "role": "teacher", "id": 1})
    check("Cập nhật liên hệ; bỏ qua trường định danh giả mạo", "student1.updated@example.com" in r.text and 'value="student1" disabled' in r.text and 'value="Lê Phương Linh" disabled' in r.text)
    check("Role vẫn là sinh viên", get(student, "student-form").status_code == 403)
    r = post(student, "profile_save", {"email": "student1@example.com", "phone": "0902000001", "password": "NewPass1@A", "current_password": "wrong"})
    check("Đổi mật khẩu cần mật khẩu hiện tại", "hiện tại chưa đúng" in r.text)
    r = post(student, "profile_save", {"email": "student1@example.com", "phone": "0902000001", "password": "NewPass1@A", "current_password": "123456a@A"})
    check("Đổi mật khẩu thành công", "Đã cập nhật" in r.text)
    temp = requests.Session()
    r = post(temp, "login", {"username": "student1", "password": "NewPass1@A"}, page="login")
    check("Đăng nhập bằng mật khẩu mới", "page=dashboard" in r.url)
    post(temp, "profile_save", {"email": "student1@example.com", "phone": "0902000001", "password": "123456a@A", "current_password": "NewPass1@A"})
    r = post(student, "profile_save", {"email": "not-email", "phone": "abc"})
    check("Kiểm tra email/số điện thoại", "Email không hợp lệ" in r.text)
    xss = 'ITEST <script>alert("xss")</script>'
    r = post(student, "message_save", {"recipient_id": 4, "body": xss})
    check("Gửi tin nhắn và escape XSS", "&lt;script&gt;" in r.text and '<script>alert("xss")</script>' not in r.text)
    mid = int(re.findall(r'page=message-edit(?:&amp;|&)id=(\d+)', r.text)[0])
    check("Người nhận nhìn thấy tin nhắn", "&lt;script&gt;" in get(student2, "user", id=4).text)
    check("Không mở form sửa tin của người khác", get(teacher, "message-edit", id=mid).status_code == 403)
    check("Không sửa tin của người khác", post(student2, "message_save", {"id": mid, "body": "hacked"}).status_code == 403)
    check("Không xóa tin của người khác", post(teacher, "message_delete", {"id": mid}).status_code == 403)
    r = post(student, "message_save", {"id": mid, "body": "ITEST Tin nhắn đã sửa"})
    check("Tác giả sửa tin nhắn", "ITEST Tin nhắn đã sửa" in r.text and "Đã chỉnh sửa" in r.text)
    r = post(student, "message_delete", {"id": mid})
    check("Tác giả xóa tin nhắn", "ITEST Tin nhắn đã sửa" not in r.text)
    r = upload(student, "assignment_create", {"title": "ITEST Invalid", "description": "test"}, "test.txt", b"test")
    check("Chặn sinh viên giao bài", r.status_code == 403)
    r = upload(teacher, "assignment_create", {"title": "ITEST File Executable", "description": "test"}, "shell.php", b"<?php echo 1;", "application/x-php")
    check("Chặn file PHP", "Chỉ nhận" in r.text)
    r = upload(teacher, "assignment_create", {"title": "ITEST Fake PDF", "description": "test"}, "fake.pdf", b"plain text", "application/pdf")
    check("Chặn phần mở rộng/MIME không khớp", "Chỉ nhận" in r.text)
    r = upload(teacher, "assignment_create", {"title": "ITEST Too Large", "description": "test"}, "large.txt", b"a" * (10485760 + 1))
    check("Chặn file quá 10 MB", "tối đa" in r.text.lower() or "vượt dung lượng" in r.text)
    content = "ITEST Đề bài: hoàn thành chức năng PHP thuần.\n".encode()
    r = upload(teacher, "assignment_create", {"title": "ITEST Bài tập", "description": "ITEST Mô tả"}, "de bai.txt", content)
    aid = response_id(r)
    check("Giáo viên upload bài tập", "ITEST Bài tập" in r.text)
    r = get(student, "download", kind="assignment", id=aid)
    check("Sinh viên tải đúng nội dung đề", r.status_code == 200 and r.content == content)
    check("Tải file qua attachment", "attachment;" in r.headers.get("Content-Disposition", "") and r.headers.get("Content-Type") == "application/octet-stream")
    r = upload(student, "submission_create", {"assignment_id": aid}, "bai lam.txt", "ITEST Bài làm lần 1".encode())
    check("Sinh viên nộp đúng bài tập", "Đã nộp bài thành công" in r.text)
    r = get(teacher2, "submissions", id=aid)
    subid = int(re.search(r'kind=submission(?:&amp;|&)id=(\d+)', r.text).group(1))
    check("Cả hai giáo viên xem bài nộp", "bai lam.txt" in r.text and "bai lam.txt" in get(teacher, "submissions", id=aid).text)
    check("Sinh viên không xem danh sách bài làm", get(student, "submissions", id=aid).status_code == 403)
    check("Sinh viên không tải bài làm qua ID", get(student2, "download", kind="submission", id=subid).status_code == 403)
    r = upload(student, "submission_create", {"assignment_id": aid}, "bai moi.txt", "ITEST Bài làm thay thế".encode())
    r = get(teacher, "submissions", id=aid)
    check("Nộp lại thay thế bản trước", r.text.count("bai moi.txt") == 1 and "bai lam.txt" not in r.text)
    check("Giáo viên tải bản mới nhất", get(teacher, "download", kind="submission", id=subid).content == "ITEST Bài làm thay thế".encode())
    check("Giáo viên không nộp bài như sinh viên", upload(teacher, "submission_create", {"assignment_id": aid}, "test.txt", b"test").status_code == 403)
    r = upload(teacher, "challenge_create", {"title": "ITEST Challenge", "hint": "ITEST Một ngày có gió"}, "sai_ten.txt", b"A short original test text.")
    check("Chặn tên challenge có dấu gạch dưới", "Tên file TXT phải không dấu" in r.text)
    # This is a generated ephemeral test filename, never an application answer fixture.
    ephemeral_name = "itest " + str(time.time_ns())
    poem = "ITEST Nội dung chỉ mở sau khi đoán đúng.\nNgày mới gọi những ước mơ.\n".encode()
    r = upload(teacher, "challenge_create", {"title": "ITEST Challenge", "hint": "ITEST Một ngày có gió"}, ephemeral_name + ".txt", poem)
    cid = response_id(r)
    check("Giáo viên tạo challenge TXT", "ITEST Challenge" in r.text)
    r = get(student, "challenge", id=cid)
    check("Gợi ý không lộ tên file/nội dung", ephemeral_name not in r.text and "Nội dung chỉ mở" not in r.text)
    r = post(student, "challenge_guess", {"challenge_id": cid, "answer": "sai dap an"})
    check("Đoán sai không lộ nội dung", "Chưa chính xác" in r.text and "Nội dung chỉ mở" not in r.text)
    r = post(student, "challenge_guess", {"challenge_id": cid, "answer": "../../config/local.php"})
    check("Chặn path traversal", "Nhập tên không dấu" in r.text and "db_password" not in r.text)
    r = post(student, "challenge_guess", {"challenge_id": cid, "answer": ephemeral_name.upper()})
    check("Đoán đúng trả nội dung UTF-8", "Nội dung chỉ mở" in r.text and "Chính xác" in r.text)
    r = post(student2, "challenge_guess", {"challenge_id": cid, "answer": ephemeral_name + ".txt"})
    check("Chấp nhận đáp án có đuôi .txt", "Nội dung chỉ mở" in r.text)
    check("GET sau khi giải không tự lộ nội dung", "Nội dung chỉ mở" not in get(student, "challenge", id=cid).text)
    check("Giáo viên không giả vai sinh viên đoán", post(teacher, "challenge_guess", {"challenge_id": cid, "answer": ephemeral_name}).status_code == 403)
    for path in ["/storage", "/config/local.php", "/database/seed.sql", "/app/bootstrap.php", "/assets/../config/local.php"]:
        r = guest.get(args.base.rstrip("/") + path)
        check("Không public " + path, r.status_code == 404)
    check("Không có route tải đáp án", get(student, "download", kind="challenge", id=cid).status_code == 404)
    check("ID không hợp lệ trả 400", get(student, "user", id="1 OR 1=1").status_code == 400)
    check("ID không tồn tại trả 404", get(student, "user", id=999999999).status_code == 404)
    check("Route không hợp lệ trả 404", get(student, "../config/local").status_code == 404)
    for _ in range(21):
        r = post(student, "challenge_guess", {"challenge_id": cid, "answer": "sai dap an"})
    check("Giới hạn lượt đoán", "thử quá nhanh" in r.text)
    locked = requests.Session()
    for _ in range(11):
        r = post(locked, "login", {"username": "itest_invalid", "password": "wrong"}, page="login")
    check("Giới hạn đăng nhập sai", "thử quá nhiều lần" in r.text)
    r = post(teacher, "student_delete", {"id": sid})
    check("Giáo viên xóa sinh viên", "Đã xóa sinh viên" in r.text and get(teacher, "user", id=sid).status_code == 404)
    r = post(student, "logout")
    check("Đăng xuất khóa lại trang", "page=login" in r.url and "page=login" in get(student, "dashboard").url)
finally:
    out = Path(__file__).resolve().parents[1] / "artifacts"
    out.mkdir(exist_ok=True)
    (out / "integration-results.json").write_text(json.dumps({"base": args.base, "checks": results, "passed": sum(x["passed"] for x in results), "total": len(results)}, ensure_ascii=False, indent=2), encoding="utf-8")
