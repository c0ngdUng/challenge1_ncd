"""Build the Vietnamese mentor-analysis and handover report (python-docx)."""
from datetime import datetime
import hashlib
import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts"
OUT.mkdir(exist_ok=True)
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)
doc = Document()
section = doc.sections[0]
section.top_margin = Inches(.75)
section.bottom_margin = Inches(.7)
section.left_margin = Inches(.85)
section.right_margin = Inches(.75)
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(7)
normal.paragraph_format.line_spacing = 1.12
for name in ["Title", "Heading 1", "Heading 2", "Heading 3"]:
    doc.styles[name].font.name = "Calibri"
    doc.styles[name].font.color.rgb = RGBColor.from_string("285D4C")
doc.styles["Heading 1"].font.size = Pt(19)
doc.styles["Heading 2"].font.size = Pt(14)
header = section.header.paragraphs[0]
header.text = "LỚP MÌNH  /  CHALLENGE 1"
header.style = doc.styles["Caption"]
header.runs[0].font.color.rgb = RGBColor.from_string("67806F")
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run("NguyenCongDung  ·  ")
field = OxmlElement("w:fldSimple")
field.set(qn("w:instr"), "PAGE")
footer._p.append(field)


def p(text, style=None):
    return doc.add_paragraph(text, style)


def h(text, level=1):
    return doc.add_heading(text, level)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Light Shading Accent 1"
    for cell, text in zip(t.rows[0].cells, headers):
        cell.text = str(text)
        for r in cell.paragraphs[0].runs:
            r.bold = True
            r.font.color.rgb = RGBColor.from_string("285D4C")
    repeat = OxmlElement("w:tblHeader")
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for values in rows:
        cells = t.add_row().cells
        for i, (cell, text) in enumerate(zip(cells, values)):
            cell.text = str(text)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(4)
                for run in paragraph.runs:
                    run.font.size = Pt(9.5)
            if widths:
                cell.width = Inches(widths[i])
    p("")
    return t


def bullets(items):
    for item in items:
        p(item, "List Bullet")


def screenshot(name, caption):
    path = OUT / name
    if path.exists():
        doc.add_picture(str(path), width=Inches(6.35))
        para = p(caption, "Caption")
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER


def new_page():
    doc.add_page_break()


# ER diagram, generated from the implemented relational design.
im = Image.new("RGB", (1600, 1000), "#f5f8f5")
d = ImageDraw.Draw(im)
font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 25)
bold = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 29)
boxes = {
    "users": (590, 40, 1010, 220, ["PK id", "UNIQUE username, email", "password_hash, role"]),
    "messages": (40, 340, 470, 540, ["PK id", "FK sender_id → users", "FK recipient_id → users", "body, created_at, updated_at"]),
    "assignments": (590, 340, 1010, 540, ["PK id", "FK teacher_id → users", "title, file metadata", "random storage_key"]),
    "challenges": (1130, 340, 1560, 540, ["PK id", "FK teacher_id → users", "title, hint, random storage_key", "NO ANSWER / NO FILENAME"]),
    "submissions": (590, 730, 1010, 940, ["PK id", "FK assignment_id, student_id", "UNIQUE assignment + student", "file metadata, submitted_at"]),
    "guess_attempts": (1130, 730, 1560, 940, ["PK student_id + challenge_id", "attempts, window_started", "NO GUESSES STORED"]),
    "login_attempts": (40, 730, 470, 940, ["PK attempt_key (hash)", "failures, window_started", "NO PASSWORDS STORED"]),
}
for points in [[(800, 220), (800, 280), (255, 280), (255, 340)], [(800, 220), (800, 340)], [(800, 220), (800, 280), (1345, 280), (1345, 340)], [(800, 540), (800, 730)], [(1345, 540), (1345, 730)], [(1010, 130), (1070, 130), (1070, 670), (900, 670), (900, 730)], [(1010, 130), (1070, 130), (1070, 820), (1130, 820)]]:
    d.line(points, fill="#7a9c86", width=4)
for name, (x1, y1, x2, y2, fields) in boxes.items():
    d.rounded_rectangle((x1, y1, x2, y2), radius=18, fill="white", outline="#b9cfbe", width=3)
    d.rounded_rectangle((x1, y1, x2, y1+56), radius=18, fill="#285d4c")
    d.text((x1+20, y1+8), name, font=bold, fill="white")
    for i, item in enumerate(fields):
        d.text((x1+18, y1+69+i*31), item, font=font, fill="#344e40")
im.save(OUT / "erd.png")

p("PHÂN TÍCH YÊU CẦU & BÁO CÁO TRIỂN KHAI", "Subtitle")
doc.add_heading("CHALLENGE 1", 0)
p("Website quản lý thông tin sinh viên, tài liệu và hoạt động của một lớp học", "Subtitle")
p("LỚP MÌNH", "Title")
p("PHP thuần · MySQL · HTML · CSS · JavaScript")
p("Người thực hiện: Nguyễn Công Dũng\nUsername nộp bài: NguyenCongDung\nGitHub: c0ngdUng\nNgày lập báo cáo: 07/12/2026")
table(["Hạng mục", "Trạng thái xác thực"], [
    ["Chức năng ứng dụng", "Đã triển khai và kiểm thử trên PHP/MySQL thực tế"],
    ["Kiểm thử HTTP", "69/69 kiểm tra đạt; chi tiết ở phụ lục"],
    ["Giao diện", "Đã kiểm tra desktop và mobile 390px"],
    ["Video", "Quay thao tác thật qua trình duyệt; MP4 có phụ đề chương"],
    ["Public hosting", "Chưa có đích hosting được cung cấp; chưa xác nhận deploy public"],
    ["Yêu cầu 000webhost", "Không còn khả thi: dịch vụ đóng ngày 14/10/2024"],
])
p("Báo cáo phân biệt kết quả đã kiểm chứng với việc cần hoàn tất trên tài khoản hosting. Không suy diễn điểm số hoặc tuyên bố đã deploy khi chưa có URL thực tế.")
new_page()
h("1. Đọc đề và xác định mục tiêu")
p("Nguồn yêu cầu là file Challenge-1a.docx do mentor cung cấp. Nhiệm vụ là xây dựng một website vận hành thật, có lưu dữ liệu MySQL, phân quyền giáo viên/sinh viên, quản lý file và có đầu ra để mentor truy cập, đọc mã và xem demo. Không chỉ dựng giao diện hoặc mô tả giải pháp.")
original = ROOT.parent / "Challenge-1a.docx"
if original.exists():
    p("SHA-256 file đề: " + hashlib.sha256(original.read_bytes()).hexdigest())
p("Đề bắt buộc PHP và không dùng framework có sẵn. Vì vậy runtime không dùng Laravel, Symfony, CodeIgniter, framework frontend hoặc ORM. PDO, session, fileinfo và password_hash là API PHP; Docker chỉ là cách đóng gói môi trường tùy chọn.")
h("1.1. Các đầu ra mentor yêu cầu", 2)
table(["Đầu ra", "Cần nộp gì", "Cách kiểm chứng"], [
    ["Mã nguồn + database", "Link project GitHub; SQL schema + tài khoản mẫu", "Clone repo, import vào DB mới, chạy ứng dụng"],
    ["Website public", "URL thật và 2 giáo viên + 2 sinh viên đúng thông tin đề", "Truy cập HTTPS từ thiết bị/mạng bên ngoài"],
    ["Video demo", "NguyenCongDung_demochallenge1.mp4", "Xem đủ luồng thao tác và kết quả chức năng"],
])
h("1.2. Các ràng buộc không nên bỏ sót", 2)
bullets([
    "Sinh viên không được sửa tên đăng nhập hoặc họ tên, kể cả giả request ngoài giao diện.",
    "Mọi người dùng trong lớp đều xem được danh sách và hồ sơ người khác; không hiển thị mật khẩu/hash.",
    "Quyền sửa/xóa tin nhắn gắn với người gửi, không tự trao quyền cho người nhận hay giáo viên.",
    "Danh sách bài nộp chỉ dành cho giáo viên. Link tải cũng phải kiểm tra vai trò.",
    "Tên file TXT là đáp án challenge; không lưu thêm tên/đáp án/hash vào DB, session hoặc file khác.",
    "Không thể dùng GitHub Pages hoặc một host chỉ chạy JavaScript để thay ứng dụng PHP/MySQL.",
])
h("2. Phân tích thang điểm và tiêu chí nghiệm thu")
rubric = [
    ["R01", "HTML/CSS rõ ràng, sạch đẹp", "1", "Giao diện đầy đủ các trang; form có nhãn; co giãn trên điện thoại"],
    ["R02", "Deploy server public, tên challenge1_<tên>", "1", "URL HTTPS từ bên ngoài; cần thống nhất nhà cung cấp thay 000webhost"],
    ["R03", "Giáo viên thêm/sửa/xóa sinh viên", "1", "Đủ username, mật khẩu, họ tên, email, điện thoại; lưu MySQL"],
    ["R04", "Sinh viên sửa hồ sơ trừ username/họ tên", "1", "Sửa liên hệ/mật khẩu; bỏ qua trường giả mạo tại server"],
    ["R05", "Danh sách, chi tiết, để lời nhắn; sửa/xóa tin", "2", "Cả hai vai trò xem được; chỉ tác giả sửa/xóa"],
    ["R06", "Giáo viên upload; sinh viên tải đề bài", "1", "Upload và tải đúng file; sinh viên không giao bài"],
    ["R07", "Sinh viên nộp theo đề; chỉ giáo viên xem", "1", "Gắn đúng bài; chặn truy cập danh sách/link tải bằng ID"],
    ["R08", "Giáo viên tạo challenge TXT + gợi ý", "1", "Tên hợp lệ, file private; không có dữ liệu đáp án bổ sung"],
    ["R09", "Sinh viên đoán đúng nhận nội dung", "1", "Đúng trả UTF-8; sai không lộ file hoặc nội dung"],
]
table(["Mã", "Yêu cầu", "Điểm", "Điều kiện đạt về kỹ thuật"], rubric)
p("Tổng điểm trong đề là 10. R02 chưa thể nghiệm thu vì chưa có hosting thay thế. Các mục còn lại có chức năng và bằng chứng kiểm thử; điểm cuối cùng thuộc đánh giá của mentor.")
h("3. Diễn giải những điểm đề chưa quy định")
table(["Điểm chưa rõ", "Quyết định áp dụng", "Lý do và tác động"], [
    ["Khách chưa đăng nhập có xem thành viên?", "Không; chỉ người dùng đã đăng nhập", "Đề nói giáo viên hoặc sinh viên; tránh public dữ liệu liên hệ"],
    ["Lời nhắn công khai hay riêng tư?", "Công khai trong lớp trên hồ sơ người nhận", "Phù hợp mô tả mục để lại tin nhắn ở trang chi tiết; UI ghi rõ"],
    ["Giáo viên nào quản lý sinh viên?", "Cả teacher1 và teacher2", "Đề phân theo vai trò, không quy định giáo viên sở hữu sinh viên"],
    ["Có xem mật khẩu ở hồ sơ không?", "Không; chỉ đặt/đổi mật khẩu", "Không thể đọc lại hash; bảo vệ thông tin đăng nhập"],
    ["Sinh viên được xem gì sau khi nộp?", "Trạng thái bài của mình, không danh sách cả lớp", "Đáp ứng yêu cầu riêng tư; giáo viên mới tải được bài làm"],
    ["Nộp lại bài xử lý ra sao?", "Thay bản trước, một bản/sinh viên/bài", "Khóa unique tại DB; đề chưa yêu cầu lịch sử phiên bản"],
    ["Tên file TXT có đuôi trong đáp án?", "Cho nhập có/không có .txt; không phân biệt hoa/thường", "Giao diện nói rõ quy tắc; so sánh filename không đuôi"],
    ["Không lưu đáp án nghĩa là gì?", "Chỉ giữ tên file gốc, không sao chép ở nơi khác", "Nếu cấm cả tên file gốc sẽ mâu thuẫn chính mô tả của đề"],
    ["Đăng ký, deadline, điểm số, đa lớp?", "Không triển khai ngoài phạm vi", "Tập trung vào các tiêu chí mentor chấm"],
])
new_page()
h("4. Thiết kế tổng thể")
p("Ứng dụng dùng cấu trúc controller/template nhẹ do project tự viết. public/index.php là điểm vào duy nhất. Request được kiểm tra phương thức, CSRF, đăng nhập và vai trò trước khi thực thi action. Tất cả truy vấn nhận dữ liệu qua tham số PDO; dữ liệu hiển thị qua hàm e().")
table(["Thành phần", "Tệp/thư mục", "Trách nhiệm"], [
    ["Entry point", "public/index.php", "Allowlist route/action, xử lý POST và chọn template"],
    ["Bootstrap", "app/bootstrap.php", "Cấu hình, session cookie, headers, xử lý lỗi"],
    ["Hạ tầng", "app/functions.php", "PDO, CSRF, validate, current user, URL, escape"],
    ["Nghiệp vụ", "app/actions.php", "Đăng nhập, quản lý người dùng, nhắn tin, giao/nộp bài, challenge"],
    ["File", "app/uploads.php", "Kiểm tra MIME/dung lượng/tên, lưu private, download kiểm tra quyền"],
    ["Dữ liệu trang", "app/pages.php", "Load dữ liệu và kiểm tra quyền trước xuất HTML"],
    ["Giao diện", "views/ + public/assets/", "Template, CSS responsive, JS xác nhận xóa"],
    ["CSDL", "database/schema.sql + seed.sql", "Schema MySQL và bốn tài khoản hash mật khẩu"],
])
h("4.1. Ranh giới public/private", 2)
p("Web server chỉ phục vụ thư mục public. app, config, database, storage, scripts và tests nằm ngoài document root. Tải đề và bài làm đi qua controller có xác thực. Challenge không có đường tải file; tên file không xuất hiện ở response gợi ý.")
p("Ứng dụng native được chạy ở 127.0.0.1:8088; MySQL kiểm thử ở 127.0.0.1:3308. Đây là môi trường riêng được tạo cho bài; không dùng dữ liệu MySQL có sẵn trên cổng 3306.")
h("4.2. Quy ước mã", 2)
p("PHP có declare(strict_types=1), thụt bốn dấu cách, snake_case cho hàm, tên biến mô tả ý nghĩa. Action kiểm tra quyền trước thay đổi dữ liệu. Template không chứa truy vấn SQL. JavaScript dùng strict mode, không inline handler. CSS dùng biến và breakpoint; UTF-8 xuyên suốt từ DB đến HTML.")
h("5. Ma trận phân quyền")
table(["Chức năng", "Khách", "Giáo viên", "Sinh viên"], [
    ["Đăng nhập", "Có", "Có", "Có"], ["Xem thành viên/hồ sơ", "Không", "Có", "Có"],
    ["Thêm/sửa/xóa sinh viên", "Không", "Có", "Không"], ["Sửa email/điện thoại/mật khẩu của mình", "Không", "Có", "Có"],
    ["Sinh viên tự đổi username/họ tên", "Không", "Quản lý qua form sinh viên", "Không"],
    ["Gửi lời nhắn", "Không", "Có", "Có"], ["Sửa/xóa lời nhắn", "Không", "Chỉ tin mình gửi", "Chỉ tin mình gửi"],
    ["Upload đề bài", "Không", "Có", "Không"], ["Xem/tải đề", "Không", "Có", "Có"],
    ["Nộp bài theo đề", "Không", "Không", "Có"], ["Xem danh sách/tải bài nộp", "Không", "Có", "Không"],
    ["Tạo challenge", "Không", "Có", "Không"], ["Đọc gợi ý", "Không", "Có", "Có"],
    ["Gửi đáp án và mở nội dung", "Không", "Không", "Có khi đúng"],
])
p("Các quyền trên được kiểm tra tại server ở cả GET và POST. Việc ẩn nút chỉ giúp giao diện rõ ràng, không thay cho kiểm tra quyền. ID do client truyền không quyết định chủ sở hữu hồ sơ hoặc tin nhắn.")
new_page()
h("6. Thiết kế cơ sở dữ liệu")
doc.add_picture(str(OUT / "erd.png"), width=Inches(6.35))
p("Quan hệ đã triển khai; login_attempts độc lập, guess_attempts chỉ lưu số lần thử.", "Caption")
table(["Bảng", "Trường chính", "Ràng buộc và ý nghĩa"], [
    ["users", "id; username; password_hash; full_name; email; phone; role; created_at", "PK id; unique username/email; role teacher hoặc student; không có mật khẩu rõ"],
    ["messages", "id; sender_id; recipient_id; body; created_at; updated_at", "Hai FK đến users; cascade khi xóa sinh viên; body tối đa 2.000 ký tự ở ứng dụng"],
    ["assignments", "id; teacher_id; title; description; original_name; storage_key; mime_type; file_size; created_at", "FK teacher; key file ngẫu nhiên unique; tiêu đề 3–160 ký tự; file tối đa 10 MB"],
    ["submissions", "id; assignment_id; student_id; original_name; storage_key; mime_type; file_size; submitted_at", "Unique (assignment_id, student_id); cascade theo bài/sinh viên; lưu bản mới nhất"],
    ["challenges", "id; teacher_id; title; hint; storage_key; created_at", "Không có answer/filename/original_name/hash; key chỉ là mã thư mục random"],
    ["login_attempts", "attempt_key; failures; window_started", "Hash username/IP; đếm sai trong cửa sổ 15 phút; không lưu mật khẩu"],
    ["guess_attempts", "student_id; challenge_id; attempts; window_started", "Khóa ghép; số lần đoán/phút; không lưu chuỗi đoán hoặc kết quả đáp án"],
])
h("6.1. Quy tắc nhất quán", 2)
bullets([
    "Xóa sinh viên kéo theo lời nhắn, bài nộp và bộ đếm challenge của sinh viên; file bài nộp cũng được dọn.",
    "Tài khoản giáo viên không thể bị sửa/xóa thông qua action quản lý sinh viên.",
    "Unique username/email có cả kiểm tra thông báo ở app và constraint tại DB.",
    "Bài nộp lại dùng upsert; chỉ có một bản cho mỗi cặp bài tập/sinh viên, xóa file cũ sau khi ghi DB thành công.",
    "Nếu ghi DB sau upload thất bại, code dọn file vừa ghi; filesystem và DB vẫn không có transaction chung khi máy dừng đột ngột.",
])
h("7. Use case và luồng nghiệm thu chi tiết")
cases = [
    ("UC01 · Đăng nhập và đăng xuất", "Mọi tài khoản trong DB", "Có username/password; form có token CSRF", "Mở trang login → nhập tài khoản → server kiểm tra hash → đổi session ID → vào tổng quan. Đăng xuất bằng POST → xóa trạng thái đăng nhập.", "Sai thông tin dùng thông báo chung; 10 lần sai/cặp username-IP trong 15 phút thì giới hạn; khách truy cập trang protected được đưa về login.", "Thử đủ bốn tài khoản; đăng xuất rồi truy cập dashboard phải trở về login."),
    ("UC02 · Giáo viên quản lý sinh viên", "teacher1 hoặc teacher2", "Đã đăng nhập vai trò teacher", "Vào Thành viên → Thêm sinh viên → điền năm trường → lưu → xem chi tiết. Chọn sửa để đổi dữ liệu; mật khẩu trống giữ nguyên. Chọn xóa và xác nhận.", "Chặn username/email trùng, email/phone sai, mật khẩu yếu, sửa/xóa giáo viên. Sinh viên giả POST vẫn bị 403.", "Tạo một sinh viên mới, teacher2 sửa, xóa rồi kiểm tra hồ sơ trả 404; dữ liệu liên quan được dọn."),
    ("UC03 · Sinh viên sửa hồ sơ", "Sinh viên đã đăng nhập", "Tài khoản đang tồn tại", "Vào Hồ sơ của tôi → đổi email/phone → lưu. Đổi mật khẩu cần mật khẩu hiện tại; mật khẩu mới phải đủ điều kiện.", "Username/họ tên chỉ đọc. Server lấy id từ session và bỏ qua username/full_name/role/id giả mạo trong body.", "Gửi request giả kèm role=teacher, full_name khác; DB vẫn giữ định danh và vai trò student."),
    ("UC04 · Xem thành viên và nhắn tin", "Giáo viên hoặc sinh viên", "Đã đăng nhập; người nhận tồn tại", "Vào Thành viên → lọc theo tên/username → xem hồ sơ → nhập lời nhắn → gửi. Tác giả mở sửa hoặc xóa tin mình gửi.", "Tin 1–2.000 ký tự; không nhắn cho chính mình. Chặn sửa/xóa tin người khác dù biết id. Escape nội dung HTML/JS.", "Cả người gửi/người nhận đều thấy tin. Người khác nhận 403 khi thử chỉnh sửa; script được hiển thị như text."),
    ("UC05 · Giáo viên giao bài", "Giáo viên", "File đúng định dạng, tối đa 10 MB", "Vào Bài tập → Giao bài → tiêu đề/mô tả/file → submit → lưu file tên random và metadata DB → hiện bài cho lớp.", "Chỉ cho TXT/PDF/DOCX/ZIP/PNG/JPG có MIME khớp. Không cho PHP hoặc PDF giả. Nếu insert lỗi, xóa file mới.", "Sinh viên thấy bài và tải byte nội dung giống file giáo viên đưa lên; sinh viên upload đề bị 403."),
    ("UC06 · Sinh viên nộp bài", "Sinh viên", "Bài tập tồn tại; file hợp lệ", "Mở bài → tải đề → chọn file bài làm → submit → gắn assignment_id và student_id từ session → báo thành công.", "Nộp lại thay bản trước. Student không mở danh sách/tải bài nộp qua ID. Teacher không giả vai student để nộp.", "Teacher1 và teacher2 tải được bản mới; student2 không tải được bài của student1; không lẫn bài giữa các assignment."),
    ("UC07 · Giáo viên tạo challenge", "Giáo viên", "TXT UTF-8 1 byte–1 MB; tên không dấu đúng quy tắc", "Nhập tiêu đề/gợi ý → chọn file TXT mang tên đáp án → submit → tạo thư mục random → giữ file nguyên tên → chỉ ghi title/hint/key/teacher vào DB.", "Chặn tên có dấu/gạch dưới/nhiều dấu cách; không lưu tên file ở metadata hoặc thông báo; không có link tải đáp án.", "Xem schema không có answer/name; response gợi ý không có tên hoặc nội dung tác phẩm; file nằm ngoài document root."),
    ("UC08 · Sinh viên giải challenge", "Sinh viên", "Challenge/file gốc tồn tại", "Mở gợi ý → POST tên dự đoán → kiểm tra role/CSRF/cú pháp/rate limit → lấy filename trong bộ nhớ → so sánh → đúng trả nội dung đã escape.", "Sai chỉ báo chưa đúng. Không dùng input để ghép path. Tối đa 20 lượt/phút. GET sau khi đúng không tự trả nội dung.", "Thử sai, path traversal, đúng có/không đuôi, chữ hoa, nội dung có dấu; chỉ response đúng có tác phẩm."),
]
for name, actor, pre, flow, errors, verify in cases:
    h(name, 2)
    table(["Thành phần", "Chi tiết"], [["Tác nhân", actor], ["Tiền điều kiện", pre], ["Luồng chính", flow], ["Nhánh lỗi/kiểm soát", errors], ["Cách nghiệm thu", verify]])
new_page()
h("8. Giải thích riêng cơ chế challenge")
p("R08 và R09 dễ bị làm sai nếu lưu một trường answer trong MySQL hoặc đổi tên file TXT sang mã random rồi lưu tên gốc. Cách đó vẫn lưu đáp án ra DB, trái đề. Bản này chỉ random hóa thư mục, không random hóa filename của TXT.")
table(["Giai đoạn", "Dữ liệu tồn tại", "Dữ liệu không tạo"], [
    ["Upload", "Tên file gốc và nội dung ở thư mục private; title/hint/key trong DB", "Không answer.txt phụ, JSON manifest, cột answer hoặc hash của đáp án"],
    ["Xem challenge", "Response chỉ chứa tiêu đề, gợi ý, form nhập", "Không hidden field tên file, không link download TXT"],
    ["Đối chiếu", "Tên file được đọc và chuỗi guess tồn tại tạm trong bộ nhớ request", "Không ghi session, DB hoặc log các chuỗi này"],
    ["Đúng", "Response POST có nội dung tác phẩm đã escape", "Không ghi lại đáp án để mở khóa bằng GET"],
    ["Sai", "Response thông báo chung; bộ đếm tăng", "Không trả tác phẩm hoặc tên file"],
])
p("Tên file hợp lệ dùng chữ ASCII hoặc số, mỗi từ cách nhau đúng một khoảng trắng, đuôi .txt. Nội dung phải UTF-8. Cho phép đáp án không phân biệt hoa/thường và bỏ đuôi .txt. Nhờ lấy đường dẫn từ storage_key đã kiểm tra, không ghép đường dẫn từ guess, nên chuỗi như ../ không thể dùng để đọc file khác.")
p("Pseudocode: require_role(student) → validate_csrf → enforce_limit → validate_guess → glob(private/random-key/*.txt) → filename_in_memory → compare → if đúng: escaped_file_content. Trong source thật, đối chiếu dùng hash_equals và không trả filename cho sinh viên.")
p("Giới hạn diễn giải: hệ điều hành đương nhiên lưu tên của file TXT gốc; đây là ngoại lệ bắt buộc từ chính đề. Không lưu thêm một bản đáp án. Video demo có thể ghi lại việc giáo viên chọn file vì đây là thao tác mentor yêu cầu chứng minh, không phải dữ liệu phục vụ đối chiếu của ứng dụng.")
h("9. Validation và phản hồi lỗi")
table(["Đầu vào", "Quy tắc server", "Phản hồi"], [
    ["Username", "3–50 chữ ASCII/số/_; unique", "Thông báo định dạng hoặc đã sử dụng"],
    ["Họ tên", "2–100 ký tự Unicode", "Thông báo độ dài"],
    ["Email", "Đúng định dạng; ≤190 ký tự; unique", "Email không hợp lệ hoặc trùng"],
    ["Điện thoại", "9–15 chữ số; tùy chọn + đầu", "Thông báo rõ quy tắc"],
    ["Mật khẩu", "8–72 byte; hoa/thường/số/ký tự đặc biệt", "Không lưu hoặc in mật khẩu ở lỗi/log"],
    ["Tin nhắn", "1–2.000 ký tự; người nhận tồn tại", "Thông báo độ dài hoặc 404"],
    ["Đề/bài làm", "1 byte–10 MB; allowlist extension và MIME", "File không hợp lệ/quá dung lượng"],
    ["Challenge", "TXT UTF-8 ≤1 MB; tên ASCII cách từ một dấu cách", "Thông báo quy tắc, không lộ tên đã lưu"],
    ["ID/route", "Số nguyên dương; route trong allowlist", "400 ID sai; 404 thiếu dữ liệu; 403 sai quyền"],
    ["CSRF/method", "Token phiên hợp lệ; GET/POST", "419 token sai; 405 method khác"],
])
p("Form lỗi redirect về trang tương ứng và hiển thị thông báo. Không lưu lại mật khẩu hoặc đáp án trong session để tự điền. Một số field hợp lệ phải nhập lại khi validation thất bại; đây là đánh đổi để hạn chế lưu dữ liệu nhạy cảm và giữ giải pháp rõ ràng.")
h("10. Các biện pháp bảo vệ đã thực hiện")
table(["Rủi ro", "Biện pháp", "Bằng chứng kiểm thử"], [
    ["SQL injection", "PDO prepare thật, bind tham số, allowlist tên bảng", "Username chứa SQL không đăng nhập; ID chứa SQL nhận 400"],
    ["CSRF", "Token cho mọi POST; kiểm tra hash_equals", "POST login thiếu token nhận 419"],
    ["XSS", "htmlspecialchars ở mọi dữ liệu động; CSP; TXT không render HTML", "Tin chứa script hiển thị đã escape"],
    ["IDOR/quyền", "Role và sender_id/session id ở server", "Sinh viên quản lý tài khoản, đọc bài nộp và sửa tin người khác đều bị chặn"],
    ["File thực thi/path traversal", "Private storage, random key, MIME/extension, attachment", "PHP, PDF giả và guess ../ bị chặn; đường private trả 404"],
    ["Mật khẩu/session", "Hash, cookie HttpOnly/SameSite, đổi session ID, timeout", "Bốn tài khoản hoạt động; đổi pass yêu cầu pass cũ; cookie có flags"],
    ["Brute force", "Đếm lỗi login và đoán trong DB, không lưu chuỗi nhạy cảm", "Vượt ngưỡng xuất hiện thông báo chờ"],
])
p("Các kiểm tra này xác nhận những tình huống đã nêu, không tương đương một cuộc pentest đầy đủ. Dung lượng tổng, file malware đính kèm, tải lớn và chống tấn công phân tán chưa thuộc phạm vi kiểm chứng.")
new_page()
h("11. Giao diện và trải nghiệm")
p("Giao diện Lớp Mình dùng nền sáng, màu xanh lá đậm, dashboard có thống kê, điều hướng theo vai trò và lời dẫn ngắn bằng tiếng Việt. Các form có label, autocomplete phù hợp, focus bàn phím, trạng thái rỗng và thông báo rõ ràng. Không cần tải font hoặc JS từ CDN.")
screenshot("desktop-dashboard.png", "Dashboard thực tế của ứng dụng khi đăng nhập giáo viên.")
screenshot("desktop-members.png", "Danh sách thành viên thực tế; dữ liệu mẫu, không phải hồ sơ sinh viên thật.")
p("Mobile được kiểm tra ở viewport 390×844 với login, dashboard, members, assignments, profile và challenges. Năm trang sau đăng nhập không bị tràn ngang. Bảng bài nộp có cuộn ngang trong container trên màn hình nhỏ; bố cục form chuyển thành một cột.")
h("12. Môi trường và cách chạy lại")
table(["Thành phần", "Giá trị đã kiểm chứng"], [
    ["Hệ điều hành", "Windows, PowerShell"], ["PHP", "8.4.28; PDO MySQL, mbstring, fileinfo"],
    ["Database", "MySQL 8.4.9, InnoDB, utf8mb4, cổng riêng 3308"], ["HTTP local", "127.0.0.1:8088, document root public"],
    ["Trình duyệt kiểm thử", "Chromium qua Playwright"], ["Video", "Browser recording thực tế; chuyển H.264 MP4 bằng FFmpeg"],
])
p("Cài mới: tạo DB/user MySQL → copy config/config.example.php thành config/local.php → cấu hình đúng host/port/user/password và storage → php scripts/setup.php → tùy chọn php scripts/demo-data.php → php -S 127.0.0.1:8088 -t public public/router.php. Có thể thay setup bằng import schema.sql rồi seed.sql; không làm cả hai.")
p("Trên máy đã chuẩn bị, không import lại. scripts/start-local.ps1 dùng PHP portable và MySQL data riêng trong challenge1_workspace/runtime. Cấu hình local chứa mật khẩu DB, đã được Git ignore và loại khỏi gói mã nguồn công khai.")
p("Dockerfile và compose.yaml cung cấp phương án PHP/Apache + MySQL với volume bền vững. Docker daemon ở máy đang tắt nên Docker build chưa được chạy; không ghi nhận Docker đã kiểm thử runtime.")
h("13. Triển khai public và xử lý yêu cầu đã lỗi thời")
p("Theo Hostinger, 000webhost đã đóng cửa hoàn toàn ngày 14/10/2024. Vì vậy không thể tạo website challenge1_<tên>.000webhostapp.com. Cần mentor chấp nhận hosting PHP/MySQL thay thế. Công nghệ và chức năng của bài không thay đổi theo nhà cung cấp.")
p("Tên project theo người dùng: challenge1_NguyenCongDung. Nếu hosting không cho dấu gạch dưới trong hostname, dùng challenge1-nguyencongdung làm slug public và ghi rõ tên project tương ứng. Ví dụ hostname trong đề không được coi là một URL đã tồn tại.")
table(["Bước", "Việc cần làm", "Tiêu chí kiểm tra"], [
    ["1", "Tạo dịch vụ PHP 8.2+/MySQL, DNS/subdomain và HTTPS", "Truy cập từ mạng ngoài được"],
    ["2", "Đưa source lên; document root trỏ public", "app/config/storage không thể truy cập trực tiếp"],
    ["3", "Tạo DB/user giới hạn quyền; import schema rồi seed", "Bốn tài khoản mẫu đăng nhập thành công"],
    ["4", "Tạo local.php trên server, secure cookie=true, storage ngoài web root", "HTTPS giữ session; không lộ secret"],
    ["5", "Cấp quyền ghi storage, cấu hình upload 10M/post 12M", "Upload, tải file và nộp lại đúng"],
    ["6", "Tạo đề/challenge và bài nộp qua UI", "Có dữ liệu để mentor kiểm tra"],
    ["7", "Chạy nghiệm thu public, ghi URL thật vào bài nộp", "Không nhầm localhost/GitHub Pages với host PHP"],
])
p("Với shared hosting cố định public_html: đặt app/config/views/storage ở thư mục private bên ngoài, chỉ đưa nội dung public vào public_html và sửa đường require bootstrap ở index.php. Với VPS: compose bind localhost, reverse proxy HTTPS và backup cả DB lẫn uploads. README có hướng dẫn từng bước cho cả hai cách.")
p("Trạng thái hiện tại: chưa có đích hosting/quyền truy cập được cung cấp, nên chưa có public URL được xác nhận. Bộ source, SQL và hướng dẫn deploy đã sẵn sàng; không dùng một link giả để hoàn tất biểu mẫu.")
new_page()
h("14. Kế hoạch và kết quả kiểm thử")
p("Kiểm thử tích hợp chạy trực tiếp qua HTTP vào PHP và DB MySQL thật. Test tạo dữ liệu ITEST, xác nhận response/redirect/nội dung byte/HTTP status, rồi có lệnh cleanup riêng. Không thay DB bằng mock, không chấm đạt chỉ dựa trên giao diện.")
result_path = OUT / "integration-results.json"
results = json.loads(result_path.read_text(encoding="utf-8")) if result_path.exists() else {"checks": [], "passed": 0, "total": 0}
p(f"Kết quả thực tế: {results['passed']}/{results['total']} kiểm tra đạt. Cú pháp PHP đã kiểm tra trên toàn bộ source PHP; giao diện được mở thực tế trong Chromium. Chi tiết từng kiểm tra nằm ở phụ lục A và artifacts/integration-results.json.")
table(["Nhóm", "Phạm vi đã kiểm tra"], [
    ["Tài khoản", "4 login; logout; SQL injection; CSRF; cookie; rate limit"],
    ["Sinh viên/hồ sơ", "CRUD; trùng; không sửa giáo viên; chặn role giả; đổi mật khẩu; validation"],
    ["Tin nhắn", "Gửi; nhận; sửa/xóa đúng tác giả; chặn người khác; XSS"],
    ["File/bài tập", "Upload thật; MIME sai; PHP; quá 10 MB; download đúng byte; nộp lại"],
    ["Phân quyền bài nộp", "Cả hai giáo viên xem; sinh viên chặn list/download; giáo viên không nộp thay"],
    ["Challenge", "Tên sai; TXT; gợi ý không leak; guess sai/đúng; đuôi/case; traversal; rate limit"],
    ["Ranh giới web root", "Private endpoints trả 404; route và ID không hợp lệ; không tải challenge"],
])
p("Chạy lại: python tests/integration.py --base http://127.0.0.1:8088 --allow-demo-writes, sau đó php tests/cleanup.php --allow-demo-writes. Chỉ chạy trên DB demo riêng vì test tạo/sửa/xóa dữ liệu. Không tự động chạy vào production.")
h("15. Kịch bản video demo để mentor đối chiếu")
p("Video có tên NguyenCongDung_demochallenge1.mp4. Nội dung là bản ghi thao tác thật trên trình duyệt, có phụ đề tên chương; không có thuyết minh âm thanh. Mật khẩu student1 được đổi để demo rồi phục hồi đúng giá trị bắt buộc trước khi kết thúc.")
table(["Chương", "Nội dung", "Yêu cầu được chứng minh"], [
    ["01", "teacher1 đăng nhập, dashboard", "Tài khoản giáo viên, giao diện"],
    ["02", "Thêm, sửa và xóa sinh viên demo", "CRUD đủ trường"],
    ["03", "Xem hồ sơ; gửi, sửa, xóa tin", "Thành viên và quyền tin nhắn"],
    ["04", "Upload đề bài bằng giáo viên", "Giao bài"],
    ["05", "Upload TXT, nhập gợi ý, tạo challenge", "Challenge theo filename"],
    ["06", "student1 sửa liên hệ và mật khẩu", "Chỉ sửa thông tin được phép"],
    ["07", "Tải đề và nộp bài tương ứng", "Đọc đề/nộp bài"],
    ["08", "Sinh viên thử trang bài nộp và bị từ chối", "Phân quyền server"],
    ["09", "Đoán sai, rồi đúng và mở tác phẩm", "Chỉ trả nội dung khi đúng"],
    ["10", "Sinh viên nhắn cho teacher2", "Gửi lời nhắn giữa các vai trò"],
    ["11", "teacher2 xem/tải bài làm", "Quyền giáo viên thứ hai"],
    ["12", "student2 đăng nhập, xem thành viên/bài", "Tài khoản sinh viên thứ hai"],
])
h("16. Bàn giao và checklist nộp bài")
table(["Tệp/nguồn", "Mục đích"], [
    ["GitHub c0ngdUng/challenge1_NguyenCongDung", "Mã nguồn, schema/seed, hướng dẫn cài đặt; URL thực được ghi ở phần bàn giao cuối"],
    ["Challenge1_PhanTich_Va_BaoCao_NguyenCongDung.docx/.pdf", "Phân tích đề, quyết định, thiết kế, triển khai và kiểm thử"],
    ["NguyenCongDung_demochallenge1.mp4", "Video chức năng thật"],
    ["challenge1_NguyenCongDung_Source.zip", "Gói mã nguồn sạch, không chứa config bí mật hoặc dữ liệu đáp án"],
    ["README.md", "Hướng dẫn kỹ thuật chi tiết, cài native/Docker/shared host/VPS"],
    ["artifacts/*.png + integration-results.json", "Bằng chứng UI và kiểm thử trong bộ bàn giao"],
])
bullets([
    "Mở GitHub project và xác nhận source/SQL tải được.",
    "Cài source/SQL vào DB rỗng, thử lại bốn tài khoản với 123456a@A.",
    "Sau khi có hosting, hoàn tất URL public thật và kiểm tra từ mạng bên ngoài.",
    "Kiểm tra video mở được, đúng tên username và có đủ các chức năng.",
    "Đính kèm báo cáo và ghi chú về 000webhost để mentor hiểu phần cần thay thế.",
])
h("17. Những giới hạn cần biết khi đánh giá")
bullets([
    "Chưa xác nhận deploy public vì chưa có hosting. Phần 1 điểm triển khai phải nghiệm thu riêng.",
    "Docker build chưa chạy; native PHP/MySQL là môi trường đã kiểm thử.",
    "Chưa kiểm thử tải đồng thời lớn, giới hạn quota tổng, malware scanning hoặc chống brute force phân tán.",
    "Mất file gốc trong storage sẽ làm đề/bài nộp/challenge không tải/đối chiếu được. Backup phải bao gồm DB và storage.",
    "Danh sách chưa phân trang; phù hợp quy mô một lớp. Chưa có deadline, điểm số, lịch sử bài nộp hoặc đa lớp vì không thuộc đề.",
    "Quy tắc tin nhắn công khai trong lớp là diễn giải đã công bố, cần điều chỉnh nếu mentor muốn tin nhắn riêng.",
])
h("18. Tài liệu tham khảo và nguồn xác minh")
for line in [
    "[1] Challenge-1a.docx — đề do mentor cung cấp; nguồn yêu cầu và thang điểm.",
    "[2] Hostinger, Free hosting provider 000webhost closes: https://www.hostinger.com/blog/000webhost-closes/ — ngày đóng cửa 14/10/2024.",
    "[3] PHP Manual, password_hash: https://www.php.net/manual/en/function.password-hash.php — API hash mật khẩu.",
    "[4] PHP Manual, PDO prepared statements: https://www.php.net/manual/en/pdo.prepared-statements.php — truy vấn tham số hóa.",
    "[5] Tài liệu PHP cơ bản mentor nêu trong đề: http://giasutinhoc.vn/chuyen-muc/lap-trinh/lap-trinh-php-co-ban/ — tham chiếu nguyên văn URL từ đề, không khẳng định đã kiểm chứng nội dung website.",
    "Các nguồn web [2]–[4] được kiểm tra ngày 07/12/2026. Phân tích, thiết kế và kết quả chạy trong báo cáo là của project này.",
]:
    p(line)
new_page()
h("Phụ lục A. Danh sách kiểm thử thực tế")
table(["STT", "Kiểm tra", "Kết quả"], [[i+1, x["name"], "ĐẠT" if x["passed"] else "CHƯA ĐẠT"] for i, x in enumerate(results["checks"])])
h("Phụ lục B. Các route/action trọng tâm")
table(["Trang / action", "Phương thức", "Kiểm soát chính"], [
    ["login / action=login", "GET / POST", "CSRF + hash + rate limit"], ["action=logout", "POST", "CSRF; xóa session đăng nhập"],
    ["users, user", "GET", "Đăng nhập; không render mật khẩu"], ["student-form / student_save, student_delete", "GET / POST", "Teacher; target phải student"],
    ["profile / profile_save", "GET / POST", "ID từ session; allowlist email/phone/password"],
    ["message-edit / message_save, message_delete", "GET / POST", "sender_id bằng current user khi sửa/xóa"],
    ["assignment-new / assignment_create", "GET / POST", "Teacher + kiểm tra file"],
    ["assignment / submission_create", "GET / POST", "Student khi nộp; assignment tồn tại"],
    ["submissions; download kind=submission", "GET", "Teacher ở cả list và download"],
    ["download kind=assignment", "GET", "Đăng nhập; metadata từ DB; attachment"],
    ["challenge-new / challenge_create", "GET / POST", "Teacher; TXT/tên hợp lệ; không lưu đáp án"],
    ["challenge / challenge_guess", "GET / POST", "Student cho POST; đúng mới trả nội dung"],
])
path = DOCS / "Challenge1_PhanTich_Va_BaoCao_NguyenCongDung.docx"
doc.core_properties.title = "Challenge 1 — Phân tích yêu cầu và báo cáo triển khai"
doc.core_properties.author = "Nguyễn Công Dũng"
doc.core_properties.subject = "PHP thuần / MySQL / Quản lý lớp học"
doc.save(path)
print(path)
