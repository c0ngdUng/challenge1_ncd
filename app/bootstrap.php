<?php

declare(strict_types=1);

define('ROOT', dirname(__DIR__));
if (! is_file(ROOT.'/config/local.php')) {
    http_response_code(503);
    exit('Chưa cấu hình ứng dụng. Đọc README.md và tạo config/local.php.');
}
$config = require ROOT.'/config/local.php';
date_default_timezone_set('Asia/Ho_Chi_Minh');
ini_set('session.use_strict_mode', '1');
ini_set('session.use_only_cookies', '1');
session_name('classroom_session');
session_set_cookie_params([
    'lifetime' => 0,
    'path' => ($config['base_path'] ?: '').'/',
    'secure' => (bool) $config['cookie_secure'],
    'httponly' => true,
    'samesite' => 'Lax',
]);
session_start();
header('Content-Type: text/html; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Referrer-Policy: same-origin');
header('Cache-Control: no-store');
header("Content-Security-Policy: default-src 'self'; style-src 'self'; script-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'");
if ($config['cookie_secure']) {
    header('Strict-Transport-Security: max-age=31536000');
}
require ROOT.'/app/functions.php';
require ROOT.'/app/uploads.php';
require ROOT.'/app/actions.php';

set_exception_handler(static function (Throwable $error): void {
    // Do not log request bodies, passwords, challenge filenames, or answers.
    error_log('Classroom internal error: '.get_class($error).' code='.$error->getCode());
    http_response_code(500);
    echo '<!doctype html><html lang="vi"><meta charset="utf-8"><title>Lỗi hệ thống</title>';
    echo '<h1>Chưa thể xử lý yêu cầu</h1><p>Vui lòng thử lại hoặc liên hệ giáo viên.</p></html>';
});
