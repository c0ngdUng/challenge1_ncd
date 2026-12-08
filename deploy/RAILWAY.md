# Triển khai PHP thuần và MySQL trên Railway

Project: `challenge1_ncd`; dịch vụ web: `challenge1-ncd`; database: `MySQL`.
Địa chỉ được cấp: https://challenge1-ncd-production.up.railway.app
Chỉ nghiệm thu public sau khi deployment thành công và kiểm tra HTTP/đăng nhập thực tế.

000webhost đã ngừng hoạt động ngày 14/10/2024 theo
[thông báo Hostinger](https://www.hostinger.com/blog/000webhost-closes/).
Người dùng chọn Railway làm dịch vụ thay thế. Tên project giữ cấu trúc
`challenge1_<tên viết tắt>`; hostname dùng dấu gạch ngang vì nhãn hostname
không dùng dấu gạch dưới. Ngoại lệ nhà cung cấp/tên miền cần được nêu khi nộp bài.

## Cấu hình runtime

`Dockerfile` dùng PHP 8.4 + Apache, không dùng framework PHP. Document root
là `/var/www/html/public`; app, config, database và storage nằm ngoài public root.
Ảnh Docker chứa cấu hình đọc biến môi trường, không chứa mật khẩu thật.

| Biến trên dịch vụ web | Giá trị |
| --- | --- |
| `DB_HOST` | `${{MySQL.MYSQLHOST}}` |
| `DB_PORT` | `${{MySQL.MYSQLPORT}}` |
| `DB_NAME` | `challenge1a` (database riêng cho Challenge-1a) |
| `DB_USER` | Tài khoản MySQL riêng của ứng dụng; template ban đầu cấp qua `${{MySQL.MYSQLUSER}}` |
| `DB_PASSWORD` | Mật khẩu bí mật tương ứng, đặt trong Railway Variables |
| `PORT` | `8080` |
| `COOKIE_SECURE` | `true` |
| `TRUST_RAILWAY_PROXY` | `true` chỉ với HTTP ingress Railway; dùng X-Real-IP do edge ghi đè cho giới hạn đăng nhập |
| `STORAGE_PATH` | `/var/www/html/storage` |
| `INITIALIZE_EMPTY_DATABASE` | `true` cho lần cài đầu; chỉ khởi tạo khi DB hoàn toàn trống |

Gắn volume riêng vào `/var/lib/mysql` của dịch vụ database và volume riêng vào
`/var/www/html/storage` của web. Không lưu upload trên filesystem tạm của container.
Chỉ chạy một replica web với volume này. MySQL dùng mạng riêng của project.

Script `docker/start-web.sh` lấy cổng từ `PORT`, chạy kiểm tra/khởi tạo database,
đặt quyền ghi volume cho `www-data` rồi khởi chạy Apache. Script chờ kết nối MySQL
tối đa 30 lần; không xóa hay nhập lại dữ liệu đã có. Nếu schema dở dang, startup
dừng và giữ nguyên dữ liệu để xử lý. Sau lần cài đầu có thể tắt
`INITIALIZE_EMPTY_DATABASE`; ứng dụng vẫn khởi động với schema hiện hữu.

Healthcheck: `/index.php?page=login`, timeout 300 giây; domain public trỏ cổng 8080.
Các thông số này được đặt trên dịch vụ Railway, không dùng file config legacy.
Không bật TCP proxy cho web. Chỉ bật chế độ tin header khi các workload mạng riêng
trong environment cũng đáng tin cậy. Thiếu/sai X-Real-IP dùng bucket unverified;
chạy local/shared hosting giữ tùy chọn này false và dùng REMOTE_ADDR.

## Cập nhật

Chạy tại checkout đúng project, kiểm tra `railway status` trước khi thao tác:

```text
railway up --service challenge1-ncd --detach
railway service list --json
railway logs --service challenge1-ncd --lines 100
```

Sau deploy, kiểm tra HTTPS, bốn tài khoản, CRUD sinh viên, lời nhắn, upload/tải đề,
nộp bài, phân quyền danh sách/tải bài làm và challenge đúng/sai. Kiểm tra lại
database cùng file upload sau restart. Không chạy cleanup trên database thật;
chỉ xóa fixture ITEST đã tạo trong đợt nghiệm thu demo.

## Duy trì hosting

Railway cấp credit trial có thời hạn; đây không phải cam kết hosting miễn phí
vĩnh viễn. Tại thời điểm bắt đầu triển khai, tài khoản còn 26 ngày trial và khoảng
4,55 USD credit. Xem trạng thái thực tế trong Billing trước hạn nộp/nghiệm thu.
Không có thao tác nâng gói hoặc thêm phương thức thanh toán trong lần triển khai này.

Nguồn kỹ thuật: [Dockerfiles](https://docs.railway.com/builds/dockerfiles),
[MySQL](https://docs.railway.com/databases/mysql),
[Volumes](https://docs.railway.com/volumes/reference),
[Healthchecks](https://docs.railway.com/deployments/healthchecks),
[Pricing](https://railway.com/pricing).
