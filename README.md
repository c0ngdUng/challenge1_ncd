# Challenge 1 · Nguyễn Công Dũng

**Lớp Mình** — website quản lý sinh viên, tài liệu, bài tập và trò chơi giải đố cho một lớp học. Viết bằng **PHP thuần + MySQL**, không dùng framework, Composer, Bootstrap hay thư viện JavaScript bên ngoài ở runtime.

Project hosting: `challenge1_ncd`. Kho mã nguồn: https://github.com/c0ngdUng/challenge1_ncd. Chủ tài khoản: `c0ngdUng`.

[Báo cáo kiểm định PDF](docs/Challenge1_KiemDinh_DoiChieu_YeuCau_20261208.pdf) · [Báo cáo Word](docs/Challenge1_KiemDinh_DoiChieu_YeuCau_20261208.docx) · [Video và bộ bàn giao](https://github.com/c0ngdUng/challenge1_ncd/releases/tag/v1.1.0)

## Trạng thái bàn giao

- **Website public:** https://challenge1-ncd-production.up.railway.app
- PHP 8.4/Apache + MySQL thật; database riêng `challenge1a`, hai volume lưu bền database và upload; HTTPS và cookie Secure.
- Đã chạy lại **69/69 kiểm tra HTTP** và **51/51 nghiệm thu bổ sung** trên bản public. Bản ZIP gốc cũng được kiểm tra độc lập; không dùng kết quả local thay bằng chứng hosting.
- Đã sửa các khác biệt trên hosting: HTTP 403 cho CSRF, header nosniff không lặp, chọn Apache prefork và tính giới hạn đăng nhập theo IP khách từ Railway HTTP edge.
- Bốn tài khoản theo đề giữ nguyên; database mẫu dùng `schema.sql` + `seed.sql`, không chứa đáp án challenge hoặc mật khẩu database.
- Đã có video MP4 thao tác trên chính hosting public; báo cáo đối chiếu đầy đủ yêu cầu và bằng chứng trong release v1.1.0.
- **Ngoại lệ so với đề cũ:** 000webhost ngừng hoạt động từ 14/10/2024. Người dùng chọn Railway thay thế; project giữ tên `challenge1_ncd`, hostname dùng `challenge1-ncd`. Railway trial có hạn; kiểm tra Billing trước ngày nghiệm thu, không coi đây là hosting miễn phí vĩnh viễn.
- Kho `challenge1_NguyenCongDung` cũ hiện trả 404; kho `challenge1_ncd` thay thế đã giữ lịch sử source và bổ sung bản hoàn chỉnh. Các báo cáo cũ trong docs là lịch sử; báo cáo kiểm định ngày 08/12/2026 là bản hiện hành.

## Tài khoản mentor yêu cầu

| Vai trò | Tên đăng nhập | Mật khẩu |
| --- | --- | --- |
| Giáo viên | `teacher1` | `123456a@A` |
| Giáo viên | `teacher2` | `123456a@A` |
| Sinh viên | `student1` | `123456a@A` |
| Sinh viên | `student2` | `123456a@A` |

Đây là tài khoản demo theo đề. Dữ liệu cá nhân mẫu dùng `example.com`, không dùng thông tin sinh viên thật.

## Đối chiếu thang điểm

| Tiêu chí trong đề | Điểm | Cách thực hiện |
| --- | ---: | --- |
| Giao diện HTML/CSS sạch, rõ ràng | 1 | Responsive; sidebar, dashboard, thẻ thành viên, biểu mẫu có nhãn, thông báo, trạng thái rỗng |
| Deploy public và tên website | 1 | Đã deploy HTTPS trên Railway; xem URL và ngoại lệ 000webhost ở trên |
| Giáo viên thêm/sửa/xóa sinh viên | 1 | Cả hai giáo viên quản lý sinh viên; không được dùng luồng này sửa/xóa giáo viên |
| Sinh viên sửa thông tin của mình | 1 | Sửa email, điện thoại, mật khẩu; server bỏ qua username, full_name, role, id gửi giả |
| Danh sách, chi tiết, nhắn tin, sửa/xóa tin | 2 | Mọi tài khoản đã đăng nhập xem hồ sơ; chỉ người gửi sửa/xóa lời nhắn của mình |
| Giáo viên upload đề; sinh viên tải | 1 | Đề có file, tiêu đề và hướng dẫn; tải file qua controller |
| Sinh viên nộp; chỉ giáo viên xem danh sách | 1 | Bài nộp gắn assignment_id và student_id; cấm sinh viên truy cập cả danh sách lẫn link tải bài nộp |
| Giáo viên tạo challenge TXT + gợi ý | 1 | Giữ nguyên tên file hợp lệ trong thư mục private ngẫu nhiên; DB không lưu tên/đáp án/hash |
| Sinh viên đoán đúng để nhận nội dung | 1 | Đối chiếu tên file trong bộ nhớ; chỉ response POST đúng mới có nội dung |
| **Tổng** | **10** | Đây là đối chiếu phạm vi, không phải điểm mentor đã chấm |

## Các quyết định khi đề chưa nói rõ

1. Một lớp duy nhất, không cần bảng lớp hoặc chức năng tạo lớp.
2. Phải đăng nhập mới xem thành viên và tài liệu. Không có đăng ký tự do hoặc vai trò admin ngoài đề.
3. Lời nhắn là nội dung công khai trên hồ sơ đối với thành viên đã đăng nhập, không phải chat riêng. Giao diện thông báo rõ điều này. Người nhận và giáo viên không được sửa/xóa lời nhắn người khác gửi.
4. Họ tên và tên đăng nhập sinh viên chỉ giáo viên quản lý. Mật khẩu luôn được hash; trang chi tiết không hiển thị mật khẩu hoặc hash.
5. Sinh viên chỉ thấy trạng thái/file-name của chính bài mình đã nộp, không có danh sách bài nộp của lớp. Chỉ giáo viên tải được bài làm. Cả hai giáo viên có thể xem để đúng yêu cầu theo vai trò.
6. Mỗi sinh viên có một bản nộp cho mỗi bài. Nộp lại thay file cũ; thời gian nộp được cập nhật. Đề không yêu cầu lịch sử phiên bản, deadline, chấm điểm hoặc điểm danh.
7. Challenge nhận tên ASCII chữ/số, các từ cách nhau đúng một dấu cách; đuôi `.txt` viết thường. Đoán không phân biệt hoa/thường, chấp nhận có hoặc không có `.txt`. Không cho gạch dưới, dấu tiếng Việt, dấu `/` hoặc `..`.
8. Không lưu đáp án thêm ở cột DB, file JSON/TXT khác, session hoặc log. Tên của **chính file TXT được upload** là dữ kiện đáp án duy nhất; nếu cấm cả tên này thì mâu thuẫn với đề. Gợi ý có thể dẫn đến đáp án nhưng không chép nguyên đáp án.
9. Nhập sai không trả nội dung; tải lại bằng GET sau khi đoán đúng cũng không tự mở nội dung. Không có endpoint tải file đáp án.
10. Bổ sung giới hạn upload và kiểm tra bảo mật để ứng dụng có thể chạy trên server public; không mở rộng sang các chức năng ngoài bài.

## Cấu trúc

```text
app/                 Bootstrap, PDO, helpers, upload, action và dữ liệu từng trang
config/              Cấu hình mẫu, Docker; local.php là bí mật và bị Git ignore
database/            schema.sql + seed.sql (bốn tài khoản)
public/              Document root duy nhất: index.php, assets, router local
views/               Template HTML/PHP; dữ liệu người dùng luôn qua e()
storage/             Upload private; không public, không commit dữ liệu chạy thật
scripts/             Setup, dữ liệu mẫu, xuất seed, quay demo
tests/               Kiểm thử HTTP và dọn dữ liệu ITEST
docker/              Cấu hình upload cho PHP
compose.yaml         PHP/Apache + MySQL, volume bền vững
```

Luồng xử lý: request → public/index.php → session/CSRF → allowlist action/page → kiểm tra quyền → PDO → template có escape. Không nối input người dùng vào tên file hoặc SQL.

## Cài bằng PHP và MySQL

Yêu cầu: PHP 8.2+ (đã kiểm thử 8.4), MySQL 8.0+ (đã kiểm thử 8.4), extensions `pdo_mysql`, `mbstring`, `fileinfo`, session. `zip` không bắt buộc vì ứng dụng không giải nén file upload. Runtime không cần Python, Node hoặc Composer.

1. Tạo database UTF-8 và tài khoản MySQL riêng, chỉ cấp quyền trên database này. Không dùng root cho website.

```sql
CREATE DATABASE challenge1 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'challenge1'@'localhost' IDENTIFIED BY 'YOUR_RANDOM_PASSWORD';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, INDEX, ALTER, REFERENCES
ON challenge1.* TO 'challenge1'@'localhost';
```

2. Sao chép `config/config.example.php` thành `config/local.php`. Điền DB host, port, tên DB, user, password. Đặt `cookie_secure=false` khi chạy HTTP trên localhost; public HTTPS dùng `true`.
3. Chạy tại thư mục project:

```powershell
php scripts/setup.php
php scripts/demo-data.php
php -S 127.0.0.1:8088 -t public public/router.php
```

4. Mở `http://127.0.0.1:8088`. Đăng nhập bằng một trong bốn tài khoản phía trên.

`setup.php` chỉ cài vào DB chưa có bảng users; không tự xóa hoặc ghi đè dữ liệu. `demo-data.php` tạo ba đề bài mẫu, không tạo đáp án challenge. Giáo viên tạo challenge qua form upload thật.

**Cách khác bằng phpMyAdmin:** import `database/schema.sql` trước, rồi `database/seed.sql`. Không chạy thêm `setup.php` sau khi import. Chạy `demo-data.php` là tùy chọn nếu hosting có CLI. Nếu không có CLI, dùng tài khoản giáo viên để giao bài và tạo challenge trên UI.

### Checkout và môi trường kiểm định mới

Checkout: `C:\Work\Pen\Audit_Challenge1\repository`. Môi trường local kiểm định dùng database riêng, không ghi vào database đang có trên máy. Các đường dẫn Downloads/runtime trong báo cáo ngày 07/12 là lịch sử; với máy mới hãy cài theo hướng dẫn PHP/MySQL hoặc Docker bên dưới.

## Chạy bằng Docker

Docker chỉ đóng gói môi trường, không phải framework PHP. Đã build Docker image và chạy PHP/Apache thật, đạt bộ kiểm thử HTTP và nghiệm thu bổ sung; restart giữ nguyên DB và upload. Compose vẫn cung cấp MySQL riêng cho cài đặt mới.

```powershell
Copy-Item .env.example .env
# Sửa DB_PASSWORD, DB_ROOT_PASSWORD trong .env thành hai chuỗi ngẫu nhiên khác nhau.
docker compose up -d --build
docker compose exec web php scripts/demo-data.php
```

Mở `http://127.0.0.1:8088`. MySQL tự import schema/seed **chỉ khi volume database mới rỗng**. File upload và database được lưu trong hai volume riêng. Không dùng `down -v` nếu muốn giữ dữ liệu. Nếu cổng 8088 đang được bản native sử dụng, đổi mapping phía host, ví dụ `127.0.0.1:8090:80`.

## Deploy public trên hosting PHP/MySQL

**Bản đang chạy:** https://challenge1-ncd-production.up.railway.app · [Cấu hình Railway và lưu bền dữ liệu](deploy/RAILWAY.md).

**InfinityFree:** xem [gói triển khai và quy trình riêng](deploy/INFINITYFREE.md). Tạo gói bằng `python scripts/package-infinityfree.py`; ZIP nằm cạnh thư mục project. Gói này phù hợp giới hạn chỉ dùng `htdocs` của InfinityFree và không chứa thông tin đăng nhập.

### Vì sao phải thay 000webhost

Hostinger thông báo 000webhost đóng cửa hoàn toàn ngày **14/10/2024**: [thông báo chính thức](https://www.hostinger.com/blog/000webhost-closes/). Không thể đăng ký lại subdomain `000webhostapp.com` như đề cũ. Người dùng đã chọn Railway thay thế; cần công bố ngoại lệ nhà cung cấp với mentor. PHP thuần và MySQL được giữ đúng đề.

Giữ tên project `challenge1_NguyenCongDung`. Nếu dịch vụ không nhận `_` trong hostname, dùng `challenge1-nguyencongdung` cho slug public và ghi rõ ánh xạ tên trong bài nộp. Chỉ điền URL thật sau khi deploy và kiểm tra từ bên ngoài.

### Phương án A — shared hosting có document root cấu hình được

1. Chọn PHP 8.2+ và bật các extensions nêu trên.
2. Tạo MySQL DB + user bằng control panel. Ghi lại đúng prefix DB/user mà hosting cấp.
3. Upload project vào một thư mục ngoài public root. **Không upload config/local.php đang dùng ở máy cá nhân.**
4. Trỏ document root của website vào `project/public`.
5. Tạo `config/local.php` trên server từ file mẫu, dùng thông tin DB server, `cookie_secure=true`, `base_path=''` cho website ở root, storage nằm ngoài web root.
6. Import schema.sql rồi seed.sql bằng phpMyAdmin.
7. Cho PHP worker quyền ghi storage (Linux thường chmod 700/750 hoặc 770 tùy owner/group; không chmod 777).
8. Bật HTTPS, ép HTTP chuyển sang HTTPS tại hosting. Không chỉ bật secure cookie trong khi website vẫn chạy HTTP.
9. Đăng nhập teacher1 để upload đề bài và challenge. Tạo một bài nộp bằng student1.
10. Dùng checklist nghiệm thu phía dưới, ghi URL thực vào tài liệu nộp.

### Phương án B — hosting cố định public_html

Ví dụ bố trí:

```text
/home/account/challenge1_private/  app/, config/, views/, storage/
/home/account/public_html/        index.php, assets/, .htaccess
```

Trong bản `public_html/index.php`, sửa duy nhất dòng require bootstrap thành đường dẫn tuyệt đối đến `challenge1_private/app/bootstrap.php`. `ROOT` được bootstrap tính theo vị trí chính nó, nên app/config/views/storage tiếp tục ở khu vực private. Không copy toàn bộ project vào public_html rồi dựa vào việc giấu link.

Nếu hosting không cho lưu file ngoài public root, cần cấu hình deny truy cập app/config/database/storage/scripts/tests trước khi sử dụng; ưu tiên chọn hosting hỗ trợ cách A/B thay vì nới lỏng cấu trúc bảo vệ file đáp án.

### Phương án C — VPS + Docker + reverse proxy HTTPS

- Đưa source lên VPS; cấu hình `.env`, chạy compose. Web mặc định chỉ bind localhost 8088, DB không publish port ra Internet.
- Đặt Nginx/Caddy trước `127.0.0.1:8088`, cấu hình DNS và chứng chỉ TLS cho tên miền thật.
- Đặt `COOKIE_SECURE=true`, restart container web. Ép HTTPS ở reverse proxy, upload body limit tối thiểu 12 MB, timeout đủ cho upload.
- Backup đồng thời volume MySQL và uploads, không chỉ sao lưu SQL.
- Phương án VPS là lựa chọn khác; bản public đã nghiệm thu của project dùng Railway theo deploy/RAILWAY.md.

### Checklist nghiệm thu bản public hiện tại

- [x] Website HTTPS public truy cập được bằng HTTP client và trình duyệt, không phụ thuộc localhost.
- [x] Cả bốn tài khoản đăng nhập đúng; mật khẩu demo đúng đề.
- [x] Giáo viên thêm/sửa/xóa sinh viên; sinh viên không truy cập được form quản lý bằng URL trực tiếp.
- [x] Sinh viên chỉ thay thông tin liên hệ/mật khẩu; họ tên và username giữ nguyên.
- [x] Xem danh sách, chi tiết; gửi/sửa/xóa tin của mình.
- [x] Upload/tải đề đúng byte; bài nộp gắn đúng assignment; teacher2 cũng xem được.
- [x] Student2 không xem danh sách và không tải được file bài làm qua ID trực tiếp.
- [x] Challenge chỉ hiện gợi ý trước khi giải; sai không trả thơ; đúng trả thơ có dấu.
- [x] URL `/storage`, `/config/local.php`, `/database/seed.sql` không lộ dữ liệu.
- [x] Tài liệu nộp có GitHub URL thật, public URL thật, bốn tài khoản, video đúng tên.

## Kiểm thử

69 kiểm tra HTTP gồm chức năng, IDOR/phân quyền, SQL injection, CSRF, XSS, file MIME, dung lượng, path traversal, giới hạn đăng nhập/đoán. Thêm 51 kiểm tra tại `tests/acceptance.py` cho đủ trường CRUD, cả bốn tài khoản, cả hai vai trò và hai kích thước màn hình. Chỉ chạy vào DB demo riêng vì test có tạo dữ liệu.

```powershell
python -m pip install requests
python tests/integration.py --base http://127.0.0.1:8088 --allow-demo-writes
python tests/acceptance.py --base http://127.0.0.1:8088 --output artifacts/acceptance
php tests/cleanup.php --allow-demo-writes
```

Cleanup chỉ xóa fixture có tiền tố ITEST trên local database tên bắt đầu `challenge1`. Không dùng trên dữ liệu thật. Kết quả JSON ở `artifacts/integration-results.json` (ignored khỏi Git; có trong bộ bằng chứng bàn giao).

Kiểm tra cú pháp:

```powershell
Get-ChildItem app,config,public,scripts,tests,views -Recurse -Filter *.php |
    ForEach-Object { php -l $_.FullName }
```

Các kiểm tra trình duyệt dùng Chromium/Playwright; website chạy độc lập với chúng. Không dùng fixture hoặc HTML dựng sẵn thay cho dữ liệu thật trong video.

## Ghi video demo lại

```powershell
python -m pip install playwright
python -m playwright install chromium
python scripts/record-demo.py --base https://challenge1-ncd-production.up.railway.app
```

Script chạy thao tác thật và ghi WebM vào artifacts/raw-video. Chỉ chạy trên DB demo; script thêm đề/challenge/bài nộp và có thể xung đột nếu username demo_student đã tồn tại. Dùng FFmpeg chuyển WebM sang H.264 MP4, tên nộp **NguyenCongDung_demochallenge1.mp4**; bộ bàn giao cũng có bản cùng nội dung tên **c0ngdUng_demochallenge1.mp4** theo username GitHub để dùng nếu mentor yêu cầu tên tài khoản. Video đã quay trong bộ bàn giao có phụ đề chương bằng tiếng Việt, không có lời thuyết minh âm thanh.

## Cơ chế challenge

```text
storage/challenges/<32 ký tự hex ngẫu nhiên>/<tên tác phẩm không dấu>.txt
```

DB lưu storage_key ngẫu nhiên, tiêu đề, gợi ý, teacher_id, thời gian. Không lưu original_name hay trường answer. Khi sinh viên POST đáp án, controller xác thực vai trò/CSRF/giới hạn lượt, kiểm tra cú pháp, tìm đúng một TXT trong thư mục đã cấp, lấy filename trong bộ nhớ, so sánh bằng hash_equals sau lowercase. Không ghép input đoán thành đường dẫn.

Nội dung TXT chỉ được đọc vào response nếu so sánh đúng, và escape trước khi hiển thị để không thực thi HTML/JS. Không đưa lời giải vào session, redirect, JSON metadata hoặc log. File vẫn tồn tại để các sinh viên khác tiếp tục chơi. Mất file gốc thì challenge không còn kiểm tra được; vì thế backup phải có cả storage.

## Bảo vệ dữ liệu và giới hạn đã biết

- Prepared statements thật của PDO; các tên bảng động chỉ lấy từ allowlist nội bộ.
- Hash mật khẩu bằng password_hash / kiểm tra bằng password_verify; CSRF cho mọi POST; session ID được đổi khi đăng nhập/đổi mật khẩu; timeout không hoạt động 60 phút.
- Cookie HttpOnly, SameSite=Lax; Secure trên HTTPS; CSP, nosniff, X-Frame-Options, no-store.
- Các kiểm tra quyền đều ở server, không chỉ ẩn nút. File bài tập/bài nộp có tên lưu ngẫu nhiên; file đáp án ngoài public root.
- File thường tối đa 10 MB; TXT challenge 1 MB; kiểm tra phần mở rộng + MIME + nguồn upload; TXT phải UTF-8. Không thực thi hoặc giải nén file upload.
- Sai đăng nhập 10 lần/15 phút trên cặp username/IP; đoán challenge tối đa 20 lần/phút/sinh viên/challenge.
- Thiết kế hướng tới quy mô một lớp. Danh sách chưa phân trang, chưa có kiểm soát dung lượng tổng/quota hoặc quét malware của file đính kèm. Tính năng đa lớp, thông báo email, reset mật khẩu tự phục vụ, chat riêng, chấm điểm, deadline và lịch sử bài nộp không thuộc phạm vi đề.
- Giới hạn lượt chưa phải giải pháp chống tấn công phân tán. Khi triển khai quy mô lớn, bổ sung rate limit ở proxy và quản lý quota.
- Ghi file và ghi DB không có transaction chung; code xóa file mới khi insert thất bại và xóa file cũ khi nộp lại. Một tiến trình bị dừng đột ngột vẫn có thể để lại file mồ côi; nên đối soát khi vận hành dài hạn.

## Code convention

PHP dùng strict_types, thụt bốn dấu cách, tên hàm snake_case, tên hằng UPPER_SNAKE_CASE; mỗi action có một trách nhiệm, kiểm tra quyền trước ghi DB. Template dùng e() tại mọi vị trí có dữ liệu động. JavaScript dùng strict mode, không inline event; CSS dùng biến màu và media queries. Toàn bộ text UTF-8; bí mật và upload bị Git ignore.

## Nguồn tham khảo

- Đề gốc: Challenge-1a.docx do mentor cung cấp.
- [Hostinger: 000webhost closes](https://www.hostinger.com/blog/000webhost-closes/) — căn cứ thay nhà cung cấp hosting.
- [PHP password_hash](https://www.php.net/manual/en/function.password-hash.php) — lưu mật khẩu dạng hash.
- [PHP PDO prepared statements](https://www.php.net/manual/en/pdo.prepared-statements.php) — truy vấn tham số hóa.
- Tài liệu cơ bản mentor nêu: http://giasutinhoc.vn/chuyen-muc/lap-trinh/lap-trinh-php-co-ban/ (tham chiếu từ đề; không phải phụ thuộc của ứng dụng).
