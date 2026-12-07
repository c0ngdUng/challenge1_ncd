<?php

declare(strict_types=1);

function action_login(): never
{
    $username = post('username');
    $password = $_POST['password'] ?? '';
    if (! is_string($password) || strlen($password) > 72 || strlen($username) > 50) {
        fail('Tên đăng nhập hoặc mật khẩu chưa đúng.');
    }
    $key = hash('sha256', strtolower($username).'|'.($_SERVER['REMOTE_ADDR'] ?? 'local'));
    $attempt = query('SELECT * FROM login_attempts WHERE attempt_key = ?', [$key])->fetch();
    if ($attempt && $attempt['failures'] >= 10 && strtotime($attempt['window_started']) > time() - 900) {
        fail('Bạn thử quá nhiều lần. Vui lòng quay lại sau 15 phút.');
    }
    $user = query('SELECT * FROM users WHERE username = ?', [$username])->fetch();
    // A fixed valid bcrypt hash also performs password work for unknown accounts.
    $hash = $user['password_hash'] ?? '$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2uheWG/igi.';
    if (! password_verify($password, $hash) || ! $user) {
        query('INSERT INTO login_attempts (attempt_key, failures, window_started) VALUES (?, 1, NOW()) ON DUPLICATE KEY UPDATE failures = IF(window_started < DATE_SUB(NOW(), INTERVAL 15 MINUTE), 1, failures + 1), window_started = IF(window_started < DATE_SUB(NOW(), INTERVAL 15 MINUTE), NOW(), window_started)', [$key]);
        fail('Tên đăng nhập hoặc mật khẩu chưa đúng.');
    }
    query('DELETE FROM login_attempts WHERE attempt_key = ?', [$key]);
    session_regenerate_id(true);
    $_SESSION = ['user_id' => (int) $user['id'], 'csrf' => bin2hex(random_bytes(32)), 'last_seen' => time()];
    flash('success', 'Chào mừng '.$user['full_name'].' trở lại!');
    redirect('dashboard');
}

function action_logout(): never
{
    $_SESSION = [];
    session_regenerate_id(true);
    flash('success', 'Bạn đã đăng xuất.');
    redirect('login');
}

function action_student_save(): never
{
    require_role('teacher');
    $id = post('id') !== '' ? id_param('id', true) : null;
    if ($id && fetch_or_404('users', $id)['role'] !== 'student') {
        abort_request(403, 'Chỉ có thể quản lý tài khoản sinh viên.');
    }
    $username = post('username');
    $name = post('full_name');
    $email = post('email');
    $phone = post('phone');
    $password = $_POST['password'] ?? '';
    if (! is_string($password)) {
        fail('Mật khẩu không hợp lệ.');
    }
    if (! preg_match('/^[a-zA-Z0-9_]{3,50}$/D', $username)) {
        fail('Tên đăng nhập cần 3–50 ký tự chữ, số hoặc dấu gạch dưới.');
    }
    text_length($name, 2, 100, 'Họ tên');
    validate_contact($email, $phone);
    if (! $id || $password !== '') {
        validate_password($password);
    }
    if (query('SELECT id FROM users WHERE (username = ? OR email = ?) AND id <> ?', [$username, $email, $id ?? 0])->fetch()) {
        fail('Tên đăng nhập hoặc email đã được sử dụng.');
    }
    if ($id) {
        query('UPDATE users SET username = ?, full_name = ?, email = ?, phone = ? WHERE id = ? AND role = \'student\'', [$username, $name, $email, $phone, $id]);
        if ($password !== '') {
            query('UPDATE users SET password_hash = ? WHERE id = ?', [password_hash($password, PASSWORD_DEFAULT), $id]);
        }
    } else {
        query("INSERT INTO users (username, password_hash, full_name, email, phone, role) VALUES (?, ?, ?, ?, ?, 'student')", [$username, password_hash($password, PASSWORD_DEFAULT), $name, $email, $phone]);
        $id = (int) db()->lastInsertId();
    }
    flash('success', 'Đã lưu thông tin sinh viên.');
    redirect('user', ['id' => $id]);
}

function action_student_delete(): never
{
    require_role('teacher');
    $id = id_param('id', true);
    if (fetch_or_404('users', $id)['role'] !== 'student') {
        abort_request(403, 'Không thể xóa tài khoản giáo viên.');
    }
    $files = query('SELECT storage_key FROM submissions WHERE student_id = ?', [$id])->fetchAll();
    query("DELETE FROM users WHERE id = ? AND role = 'student'", [$id]);
    foreach ($files as $file) {
        delete_upload('submissions', $file['storage_key']);
    }
    flash('success', 'Đã xóa sinh viên cùng tin nhắn và bài nộp liên quan.');
    redirect('users');
}

function action_profile_save(): never
{
    $user = require_login();
    $email = post('email');
    $phone = post('phone');
    validate_contact($email, $phone);
    if (query('SELECT id FROM users WHERE email = ? AND id <> ?', [$email, $user['id']])->fetch()) {
        fail('Email đã được sử dụng.');
    }
    $password = $_POST['password'] ?? '';
    $current = $_POST['current_password'] ?? '';
    if (! is_string($password) || ! is_string($current)) {
        fail('Mật khẩu không hợp lệ.');
    }
    if ($password !== '') {
        validate_password($password);
        $hash = query('SELECT password_hash FROM users WHERE id = ?', [$user['id']])->fetchColumn();
        if (! password_verify($current, $hash)) {
            fail('Mật khẩu hiện tại chưa đúng.');
        }
        query('UPDATE users SET password_hash = ?, email = ?, phone = ? WHERE id = ?', [password_hash($password, PASSWORD_DEFAULT), $email, $phone, $user['id']]);
        session_regenerate_id(true);
    } else {
        // Deliberately ignore username, full_name, role, or id supplied by the client.
        query('UPDATE users SET email = ?, phone = ? WHERE id = ?', [$email, $phone, $user['id']]);
    }
    flash('success', 'Đã cập nhật hồ sơ của bạn.');
    redirect('profile');
}

function action_message_save(): never
{
    $user = require_login();
    $body = post('body');
    text_length($body, 1, 2000, 'Tin nhắn');
    if (post('id') !== '') {
        $message = fetch_or_404('messages', id_param('id', true));
        if ((int) $message['sender_id'] !== (int) $user['id']) {
            abort_request(403, 'Bạn chỉ có thể sửa tin nhắn do mình gửi.');
        }
        query('UPDATE messages SET body = ?, updated_at = NOW() WHERE id = ? AND sender_id = ?', [$body, $message['id'], $user['id']]);
        $recipient = $message['recipient_id'];
    } else {
        $recipient = id_param('recipient_id', true);
        fetch_or_404('users', $recipient);
        if ($recipient === (int) $user['id']) {
            fail('Vui lòng gửi tin nhắn cho một thành viên khác.');
        }
        query('INSERT INTO messages (sender_id, recipient_id, body) VALUES (?, ?, ?)', [$user['id'], $recipient, $body]);
    }
    flash('success', 'Đã lưu tin nhắn.');
    redirect('user', ['id' => $recipient]);
}

function action_message_delete(): never
{
    $user = require_login();
    $message = fetch_or_404('messages', id_param('id', true));
    if ((int) $message['sender_id'] !== (int) $user['id']) {
        abort_request(403, 'Bạn chỉ có thể xóa tin nhắn do mình gửi.');
    }
    query('DELETE FROM messages WHERE id = ? AND sender_id = ?', [$message['id'], $user['id']]);
    flash('success', 'Đã xóa tin nhắn.');
    redirect('user', ['id' => $message['recipient_id']]);
}

function action_assignment_create(): never
{
    $user = require_role('teacher');
    $title = post('title');
    $description = post('description');
    text_length($title, 3, 160, 'Tiêu đề');
    text_length($description, 0, 5000, 'Mô tả');
    $file = save_upload('assignments');
    try {
        query('INSERT INTO assignments (teacher_id, title, description, original_name, storage_key, mime_type, file_size) VALUES (?, ?, ?, ?, ?, ?, ?)', [$user['id'], $title, $description, ...array_values($file)]);
    } catch (Throwable $error) {
        delete_upload('assignments', $file['storage_key']);
        throw $error;
    }
    flash('success', 'Đã giao bài tập mới cho lớp.');
    redirect('assignment', ['id' => db()->lastInsertId()]);
}

function action_submission_create(): never
{
    $user = require_role('student');
    $id = id_param('assignment_id', true);
    fetch_or_404('assignments', $id);
    $file = save_upload('submissions');
    $old = query('SELECT storage_key FROM submissions WHERE assignment_id = ? AND student_id = ?', [$id, $user['id']])->fetchColumn();
    try {
        query('INSERT INTO submissions (assignment_id, student_id, original_name, storage_key, mime_type, file_size) VALUES (?, ?, ?, ?, ?, ?) ON DUPLICATE KEY UPDATE original_name = ?, storage_key = ?, mime_type = ?, file_size = ?, submitted_at = CURRENT_TIMESTAMP', [$id, $user['id'], ...array_values($file), ...array_values($file)]);
    } catch (Throwable $error) {
        delete_upload('submissions', $file['storage_key']);
        throw $error;
    }
    if ($old) {
        delete_upload('submissions', $old);
    }
    flash('success', 'Đã nộp bài thành công. Giáo viên có thể xem bài làm của bạn.');
    redirect('assignment', ['id' => $id]);
}

function action_challenge_create(): never
{
    $user = require_role('teacher');
    $title = post('title');
    $hint = post('hint');
    text_length($title, 3, 160, 'Tiêu đề');
    text_length($hint, 5, 2000, 'Gợi ý');
    $file = validated_upload(true);
    $key = bin2hex(random_bytes(16));
    $directory = challenge_directory($key);
    if (! mkdir($directory, 0700)) {
        throw new RuntimeException('Challenge storage unavailable');
    }
    // The original TXT filename is the only source of truth for the answer.
    // Never persist its name, a copy of the answer, or an answer hash elsewhere.
    if (! move_uploaded_file($file['tmp'], $directory.'/'.$file['name'])) {
        rmdir($directory);
        throw new RuntimeException('Challenge upload failed');
    }
    @chmod($directory.'/'.$file['name'], 0600);
    try {
        query('INSERT INTO challenges (teacher_id, title, hint, storage_key) VALUES (?, ?, ?, ?)', [$user['id'], $title, $hint, $key]);
    } catch (Throwable $error) {
        remove_challenge_directory($key);
        throw $error;
    }
    flash('success', 'Đã tạo challenge. Sinh viên có thể bắt đầu giải đố.');
    redirect('challenge', ['id' => db()->lastInsertId()]);
}

function action_challenge_guess(): array
{
    $user = require_role('student');
    $id = id_param('challenge_id', true);
    $challenge = fetch_or_404('challenges', $id);
    $attempt = query('SELECT * FROM guess_attempts WHERE student_id = ? AND challenge_id = ?', [$user['id'], $id])->fetch();
    if ($attempt && $attempt['attempts'] >= 20 && strtotime($attempt['window_started']) > time() - 60) {
        fail('Bạn thử quá nhanh. Vui lòng đợi một phút.');
    }
    query('INSERT INTO guess_attempts (student_id, challenge_id, attempts, window_started) VALUES (?, ?, 1, NOW()) ON DUPLICATE KEY UPDATE attempts = IF(window_started < DATE_SUB(NOW(), INTERVAL 1 MINUTE), 1, attempts + 1), window_started = IF(window_started < DATE_SUB(NOW(), INTERVAL 1 MINUTE), NOW(), window_started)', [$user['id'], $id]);
    $guess = post('answer');
    if (strlen($guess) > 200 || ! preg_match('/^[a-zA-Z0-9]+(?: [a-zA-Z0-9]+)*(?:\.txt)?$/D', $guess)) {
        fail('Nhập tên không dấu, mỗi từ cách nhau một khoảng trắng.');
    }
    $guess = preg_replace('/\.txt$/i', '', $guess);
    $file = challenge_file($challenge['storage_key']);
    $answer = pathinfo($file, PATHINFO_FILENAME);
    if (! hash_equals(strtolower($answer), strtolower($guess))) {
        flash('error', 'Chưa chính xác. Hãy đọc lại gợi ý và thử thêm lần nữa.');
        redirect('challenge', ['id' => $id]);
    }

    // Only the successful POST response gets the content; no answer in session/DB/log.
    return ['challenge' => $challenge, 'content' => file_get_contents($file)];
}
