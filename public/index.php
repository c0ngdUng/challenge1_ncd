<?php

declare(strict_types=1);

require dirname(__DIR__).'/app/bootstrap.php';

$rawPage = $_GET['page'] ?? 'dashboard';
$page = is_string($rawPage) ? $rawPage : '';
$solved = null;
$routes = [
    'login' => 'Đăng nhập', 'dashboard' => 'Tổng quan', 'users' => 'Thành viên',
    'user' => 'Hồ sơ thành viên', 'student-form' => 'Quản lý sinh viên',
    'profile' => 'Hồ sơ của tôi', 'message-edit' => 'Sửa tin nhắn',
    'assignments' => 'Bài tập', 'assignment' => 'Chi tiết bài tập',
    'assignment-new' => 'Giao bài tập', 'submissions' => 'Bài đã nộp',
    'challenges' => 'Giải đố', 'challenge' => 'Chi tiết challenge',
    'challenge-new' => 'Tạo challenge', 'download' => 'Tải tài liệu',
];
if (! isset($routes[$page])) {
    abort_request(404, 'Trang bạn tìm không tồn tại.');
}
if ($page !== 'login') {
    require_login();
}
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    validate_csrf();
    $action = post('action');
    $actions = [
        'login', 'logout', 'student_save', 'student_delete', 'profile_save',
        'message_save', 'message_delete', 'assignment_create',
        'submission_create', 'challenge_create', 'challenge_guess',
    ];
    if (! in_array($action, $actions, true)) {
        abort_request(400, 'Thao tác không hợp lệ.');
    }
    if ($action !== 'login') {
        require_login();
    }
    try {
        $solved = ('action_'.$action)();
        $page = 'challenge';
        $_GET['id'] = (string) $solved['challenge']['id'];
    } catch (InvalidArgumentException $error) {
        flash('error', $error->getMessage());
        // Fixed allowlisted destination; no redirects to client-supplied URLs.
        $back = match ($action) {
            'login' => ['login', []],
            'student_save' => ['student-form', post('id') !== '' ? ['id' => (int) post('id')] : []],
            'profile_save' => ['profile', []],
            'message_save' => post('id') !== '' ? ['message-edit', ['id' => (int) post('id')]] : ['user', ['id' => (int) post('recipient_id')]],
            'assignment_create' => ['assignment-new', []],
            'submission_create' => ['assignment', ['id' => (int) post('assignment_id')]],
            'challenge_create' => ['challenge-new', []],
            'challenge_guess' => ['challenge', ['id' => (int) post('challenge_id')]],
            default => ['dashboard', []],
        };
        redirect(...$back);
    }
} elseif ($_SERVER['REQUEST_METHOD'] !== 'GET') {
    header('Allow: GET, POST');
    abort_request(405, 'Phương thức không được hỗ trợ.');
}
if ($page === 'download') {
    download_file();
}
if ($page === 'login' && current_user()) {
    redirect('dashboard');
}
$teacherPages = ['student-form', 'assignment-new', 'submissions', 'challenge-new'];
if (in_array($page, $teacherPages, true)) {
    require_role('teacher');
}
// Load and authorize route data before emitting page output.
require ROOT.'/app/pages.php';
$title = $routes[$page];
require ROOT.'/views/layout-top.php';
require ROOT.'/views/'.$page.'.php';
require ROOT.'/views/layout-bottom.php';
