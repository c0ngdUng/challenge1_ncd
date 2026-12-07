# Triển khai trên InfinityFree

InfinityFree hiện có PHP 8.4, MySQL/MariaDB, SSL và tên miền phụ miễn phí. Mẫu triển khai này được tạo bằng:

```powershell
python scripts/package-infinityfree.py
```

Lệnh xuất `../challenge1_NguyenCongDung_InfinityFree.zip`. Gói chỉ chứa mã runtime và cấu hình mẫu, không chứa mật khẩu hoặc tệp upload. Vì InfinityFree chỉ cho lưu tệp trong `htdocs`, gói đặt `app`, `views`, `config`, `storage` dưới đó và thêm `.htaccess` `Deny from all` cho từng thư mục nội bộ. Tệp `htdocs/index.php` gọi bootstrap bằng đường dẫn mới.

## Sau khi có tài khoản hosting

1. Tạo tên miền phụ, bật SSL và tạo MySQL database trong control panel.
2. Import `database/schema.sql` rồi `database/seed.sql` bằng phpMyAdmin của InfinityFree.
3. Upload **nội dung** thư mục `htdocs/` trong ZIP vào `htdocs/` của tên miền bằng FTP. Đảm bảo các tệp `.htaccess` cũng được upload.
4. Tạo `htdocs/config/local.php` theo `htdocs/config/local.example.php` và điền đúng host, port, DB, user, password do control panel cấp. Giữ `base_path=''`, `cookie_secure=true`, `storage_path=dirname(__DIR__).'/storage'`.
5. Kiểm tra HTTPS và bốn tài khoản mẫu. Thử trực tiếp `/config/local.php`, `/app/bootstrap.php`, `/views/login.php`, `/storage/` và một tệp upload; tất cả phải bị chặn. Với Apache, HTTP 403 là kết quả hợp lệ.
6. Chạy các luồng giáo viên/sinh viên theo `README.md` và ghi URL thật vào bài nộp. Sau khi nghiệm thu, có thể đổi mật khẩu demo nếu đề không bắt buộc giữ nguyên.

Có thể upload tự động bằng `python scripts/upload-infinityfree.py` sau khi đặt các biến môi trường `IF_FTP_HOST`, `IF_FTP_USER`, `IF_FTP_PASSWORD`, `IF_REMOTE_HTDOCS`, `IF_DB_HOST`, `IF_DB_NAME`, `IF_DB_USER`, `IF_DB_PASSWORD`. Script dùng FTP qua TLS, upload `index.php` cuối cùng, không xóa file trên server và không ghi mật khẩu DB ra ổ đĩa. Database vẫn cần tạo và import bằng control panel/phpMyAdmin trước khi chạy script.

Không dùng PHP server tích hợp để kiểm tra `.htaccess`: server này bỏ qua tệp đó. Nếu hosting không áp dụng `.htaccess` hoặc để lộ tệp riêng tư, dừng triển khai và đổi nhà cung cấp.

Nguồn: [InfinityFree features](https://www.infinityfree.com/), [quy tắc htdocs](https://forum.infinityfree.com/t/how-to-write-outside-the-htdocs-directory/34658), [giới hạn tệp](https://forum.infinityfree.com/t/file-size-and-upload-limits/49308).
