<?php

declare(strict_types=1);

if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
require dirname(__DIR__).'/app/bootstrap.php';
if (query('SELECT COUNT(*) FROM assignments')->fetchColumn() > 0 || query('SELECT COUNT(*) FROM challenges')->fetchColumn() > 0) {
    fwrite(STDERR, "Demo data already present. Nothing changed.\n");
    exit(1);
}
$teacher = query("SELECT id FROM users WHERE username = 'teacher1'")->fetchColumn();
if (! $teacher) {
    throw new RuntimeException('Run setup.php first');
}
foreach ([
    ['Thiết kế cơ sở dữ liệu lớp học', 'Xác định các thực thể, khóa chính, khóa ngoại. Viết SQL tạo bảng cho hệ thống quản lý lớp học và giải thích quan hệ giữa các bảng.', 'bai tap co so du lieu.txt'],
    ['HTML & CSS: Trang hồ sơ cá nhân', 'Thiết kế trang hồ sơ cá nhân có bố cục rõ ràng và hiển thị tốt trên điện thoại. Nộp file ZIP chứa HTML, CSS và ảnh nếu có.', 'bai tap html css.txt'],
    ['PHP: Xử lý biểu mẫu an toàn', 'Viết form liên hệ bằng PHP thuần. Kiểm tra dữ liệu đầu vào, escape nội dung khi hiển thị và bảo vệ form bằng CSRF token.', 'bai tap php.txt'],
] as [$title, $description, $name]) {
    $content = $title."\n\n".$description."\n\nYêu cầu nộp bài: ghi rõ họ tên và tên đăng nhập trong bài làm.\n";
    $key = bin2hex(random_bytes(20)).'.txt';
    file_put_contents(storage_dir('assignments').'/'.$key, $content);
    query("INSERT INTO assignments (teacher_id, title, description, original_name, storage_key, mime_type, file_size) VALUES (?, ?, ?, ?, ?, 'text/plain', ?)", [$teacher, $title, $description, $name, $key, strlen($content)]);
}
// A short original text, created for this project, avoids copyright restrictions.
// The solution itself is not included in any fixture, SQL, or this script.
// Teacher creates the challenge through the actual upload form in the demo.
echo "Three demo assignments created. Create the challenge through the teacher UI.\n";
