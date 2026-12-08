"""Record real browser actions against an isolated demo installation.

Requires Playwright + Chromium. Generates an ephemeral challenge filename only
in memory; no answer manifest or persistent answer fixture is created.
"""
import argparse
import json
import re
import secrets
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts"
OUT.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('--base', default='http://127.0.0.1:8088')
args = parser.parse_args()
BASE = args.base.rstrip('/') + '/index.php?page='
chapters = []
started = time.monotonic()


def chapter(title):
    chapters.append({"start": round(time.monotonic() - started, 2), "title": title})
    print(title, flush=True)


def pause(page, seconds=3):
    page.wait_for_timeout(seconds * 1000)


def goto(page, route):
    page.goto(BASE + route)
    page.wait_for_load_state("networkidle")


def login(page, username):
    goto(page, "login")
    page.get_by_label("Tên đăng nhập", exact=True).fill(username)
    page.get_by_label("Mật khẩu", exact=True).fill("123456a@A")
    pause(page, 2)
    page.get_by_role("button", name="Đăng nhập", exact=True).click()
    page.wait_for_load_state("networkidle")
    pause(page)


def logout(page):
    page.get_by_role("button", name="Đăng xuất", exact=True).click()
    page.wait_for_load_state("networkidle")


def current_id(page):
    return parse_qs(urlparse(page.url).query)["id"][0]


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, slow_mo=180)
    context = browser.new_context(viewport={"width": 1440, "height": 960}, record_video_dir=str(OUT / "raw-video"), record_video_size={"width": 1440, "height": 960}, accept_downloads=True)
    page = context.new_page()
    page.set_default_navigation_timeout(90000)
    page.set_default_timeout(90000)
    page.on("dialog", lambda dialog: dialog.accept())
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    chapter("01 · Giáo viên đăng nhập và xem tổng quan lớp học")
    login(page, "teacher1")
    page.screenshot(path=str(OUT / "desktop-dashboard.png"), full_page=True)
    pause(page, 4)
    chapter("02 · Thêm, sửa, xóa sinh viên")
    goto(page, "users")
    page.get_by_role("link", name="＋ Thêm sinh viên", exact=True).click()
    for name, value in [("username", "demo_student"), ("full_name", "Nguyễn Hoài An"), ("email", "demo.student@example.com"), ("phone", "0903000001"), ("password", "123456a@A")]:
        page.locator('[name="' + name + '"]').fill(value)
    pause(page, 4)
    page.get_by_role("button", name="Lưu sinh viên", exact=True).click()
    pause(page)
    page.get_by_role("link", name="Sửa sinh viên", exact=True).click()
    page.locator('[name="full_name"]').fill("Nguyễn Hoài An (đã cập nhật)")
    page.locator('[name="phone"]').fill("0903000099")
    pause(page)
    page.get_by_role("button", name="Lưu sinh viên", exact=True).click()
    pause(page)
    page.get_by_role("button", name="Xóa sinh viên", exact=True).click()
    pause(page)
    chapter("03 · Xem hồ sơ; gửi, sửa và xóa tin nhắn của mình")
    goto(page, "user&id=3")
    page.get_by_label("Gửi lời nhắn", exact=True).fill("Chào Linh, em nhớ đọc hướng dẫn trước khi nộp bài nhé!")
    page.get_by_role("button", name="Gửi tin nhắn", exact=True).click()
    pause(page)
    page.get_by_role("link", name="Sửa tin nhắn", exact=True).first.click()
    page.locator('textarea[name="body"]').fill("Chào Linh, em có thể nhắn giáo viên nếu cần hỗ trợ bài tập.")
    page.get_by_role("button", name="Lưu tin nhắn", exact=True).click()
    pause(page)
    page.get_by_role("button", name="Xóa", exact=True).first.click()
    pause(page)
    chapter("04 · Giáo viên upload đề bài tập")
    goto(page, "assignment-new")
    page.get_by_label("Tiêu đề bài tập", exact=True).fill("Thực hành PHP: Quản lý lớp học")
    page.get_by_label("Mô tả và hướng dẫn", exact=True).fill("Xây dựng chức năng quản lý sinh viên bằng PHP thuần và MySQL. Kiểm tra phân quyền và dữ liệu đầu vào. Nộp một file TXT mô tả cách thực hiện.")
    page.locator('input[type="file"]').set_input_files({"name": "de bai php.txt", "mimeType": "text/plain", "buffer": "ĐỀ BÀI THỰC HÀNH PHP\n1. Kết nối MySQL bằng PDO.\n2. Thêm, sửa, xóa sinh viên.\n3. Phân quyền giáo viên/sinh viên.\n4. Nộp báo cáo ngắn về kết quả.\n".encode()})
    pause(page, 4)
    page.get_by_role("button", name="Giao bài cho lớp", exact=True).click()
    assignment_id = current_id(page)
    pause(page, 4)
    chapter("05 · Giáo viên tạo challenge bằng file TXT và gợi ý")
    goto(page, "challenge-new")
    page.locator('input[name="title"]').fill("Một khởi đầu mới")
    # The challenge is a poem numbered with a fresh code. The hint gives an
    # arithmetic clue; the actual filename is never saved outside its TXT file.
    left = secrets.randbelow(400) + 100
    right = secrets.randbelow(400) + 100
    answer = "bai tho " + str(left + right)
    page.get_by_label("Gợi ý cho sinh viên", exact=True).fill(f"Tên tác phẩm gồm ba phần: hai từ 'bai tho', tiếp theo là kết quả phép cộng {left} + {right}. Mỗi phần cách nhau một khoảng trắng.")
    page.locator('input[type="file"]').set_input_files({"name": answer + ".txt", "mimeType": "text/plain", "buffer": "Mỗi sớm ta cùng mở trang,\nGom bao điều nhỏ, xếp hàng ước mơ.\nBạn trao một ý bất ngờ,\nLớp mình thêm một bến bờ xanh tươi.\n\n— Đoạn thơ sáng tác riêng cho bản demo —\n".encode()})
    pause(page, 5)
    page.get_by_role("button", name="Tạo challenge", exact=True).click()
    challenge_id = current_id(page)
    pause(page)
    logout(page)
    chapter("06 · Sinh viên đăng nhập; sửa email, điện thoại và mật khẩu")
    login(page, "student1")
    goto(page, "profile")
    page.get_by_label("Email", exact=True).fill("student1.demo@example.com")
    page.get_by_label("Số điện thoại", exact=True).fill("0902000011")
    page.get_by_label("Mật khẩu hiện tại", exact=True).fill("123456a@A")
    page.locator('input[name="password"]').fill("DemoPass1@A")
    pause(page, 5)
    page.get_by_role("button", name="Lưu thay đổi", exact=True).click()
    pause(page, 4)
    # Restore the mandatory credentials before finishing the demo.
    page.get_by_label("Email", exact=True).fill("student1@example.com")
    page.get_by_label("Số điện thoại", exact=True).fill("0902000001")
    page.get_by_label("Mật khẩu hiện tại", exact=True).fill("DemoPass1@A")
    page.locator('input[name="password"]').fill("123456a@A")
    page.get_by_role("button", name="Lưu thay đổi", exact=True).click()
    pause(page, 2)
    chapter("07 · Sinh viên tải đề và upload bài làm tương ứng")
    goto(page, "assignment&id=" + assignment_id)
    with page.expect_download() as info:
        page.get_by_role("link", name="Tải đề bài", exact=True).click()
    assert info.value.suggested_filename == "de bai php.txt"
    pause(page)
    page.locator('input[type="file"]').set_input_files({"name": "student1 bai lam.txt", "mimeType": "text/plain", "buffer": "BÀI LÀM CỦA STUDENT1\nEm đã thực hiện kết nối PDO, kiểm tra đầu vào và phân quyền giáo viên/sinh viên.\n".encode()})
    pause(page)
    page.get_by_role("button", name="Nộp bài làm", exact=True).click()
    pause(page, 4)
    chapter("08 · Thử truy cập danh sách bài nộp: sinh viên bị từ chối")
    goto(page, "submissions&id=" + assignment_id)
    assert "Bạn không có quyền" in page.content()
    pause(page, 5)
    chapter("09 · Giải challenge: đáp án sai và đáp án đúng")
    goto(page, "challenge&id=" + challenge_id)
    page.get_by_label("Tên tác phẩm", exact=True).fill("mot dap an sai")
    pause(page, 3)
    page.get_by_role("button", name="Kiểm tra đáp án", exact=True).click()
    pause(page, 4)
    page.get_by_label("Tên tác phẩm", exact=True).fill(answer)
    pause(page, 4)
    page.get_by_role("button", name="Kiểm tra đáp án", exact=True).click()
    assert page.get_by_test_id("challenge-content").is_visible()
    pause(page, 6)
    page.screenshot(path=str(OUT / "challenge-solved.png"), full_page=True)
    answer = None
    chapter("10 · Sinh viên gửi lời nhắn cho giáo viên")
    goto(page, "user&id=2")
    page.get_by_label("Gửi lời nhắn", exact=True).fill("Em đã hoàn thành bài tập PHP. Thầy xem giúp em nhé!")
    page.get_by_role("button", name="Gửi tin nhắn", exact=True).click()
    pause(page, 4)
    logout(page)
    chapter("11 · Giáo viên thứ hai xem và tải bài làm của sinh viên")
    login(page, "teacher2")
    goto(page, "submissions&id=" + assignment_id)
    pause(page, 5)
    with page.expect_download() as info:
        page.get_by_role("link", name="Tải bài làm", exact=True).click()
    assert info.value.suggested_filename == "student1 bai lam.txt"
    page.screenshot(path=str(OUT / "teacher-submissions.png"), full_page=True)
    pause(page)
    goto(page, "user&id=2")
    pause(page, 4)
    logout(page)
    chapter("12 · Tài khoản sinh viên thứ hai và danh sách thành viên")
    login(page, "student2")
    goto(page, "users")
    page.screenshot(path=str(OUT / "desktop-members.png"), full_page=True)
    pause(page, 5)
    goto(page, "assignments")
    pause(page, 4)
    logout(page)
    chapter("Hoàn tất · PHP thuần + MySQL · 4 tài khoản đúng yêu cầu")
    pause(page, 4)
    assert not errors, errors
    video = page.video
    context.close()
    video_path = video.path()
    browser.close()
    (OUT / "demo-chapters.json").write_text(json.dumps({"chapters": chapters, "duration": round(time.monotonic() - started, 2), "raw_video": str(video_path)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Recording saved:", video_path)
