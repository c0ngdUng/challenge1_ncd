<?php

declare(strict_types=1);

function config(string $key): mixed
{
    global $config;

    return $config[$key] ?? null;
}

function db(): PDO
{
    static $pdo;
    if (! $pdo) {
        $dsn = sprintf('mysql:host=%s;port=%d;dbname=%s;charset=utf8mb4', config('db_host'), config('db_port'), config('db_name'));
        $pdo = new PDO($dsn, config('db_user'), config('db_password'), [
            PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
            PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            PDO::ATTR_EMULATE_PREPARES => false,
        ]);
        $pdo->exec("SET time_zone = '+07:00'");
    }

    return $pdo;
}

function query(string $sql, array $params = []): PDOStatement
{
    $stmt = db()->prepare($sql);
    $stmt->execute($params);

    return $stmt;
}

function client_ip(): string
{
    if (config('trust_railway_proxy') === true) {
        // Opt in only behind Railway HTTP ingress, which overwrites X-Real-IP.
        // Missing/invalid headers share a bucket rather than rotating proxy IPs.
        $address = $_SERVER['HTTP_X_REAL_IP'] ?? '';

        return is_string($address) && filter_var($address, FILTER_VALIDATE_IP) ? $address : 'unverified';
    }

    return $_SERVER['REMOTE_ADDR'] ?? 'local';
}

function e(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8');
}

function url(string $page = 'dashboard', array $params = []): string
{
    return config('base_path').'/index.php?'.http_build_query(['page' => $page] + $params);
}

function asset(string $name): string
{
    return config('base_path').'/assets/'.$name;
}

function redirect(string $page, array $params = []): never
{
    header('Location: '.url($page, $params), true, 303);
    exit;
}

function abort_request(int $status, string $message): never
{
    http_response_code($status);
    $title = 'Yêu cầu không được thực hiện';
    $errorMessage = $message;
    require ROOT.'/views/layout-top.php';
    require ROOT.'/views/error.php';
    require ROOT.'/views/layout-bottom.php';
    exit;
}

function current_user(): ?array
{
    if (empty($_SESSION['user_id'])) {
        return null;
    }
    static $loaded = false;
    static $user = null;
    if (! $loaded) {
        $user = query('SELECT id, username, full_name, email, phone, role, created_at FROM users WHERE id = ?', [$_SESSION['user_id']])->fetch() ?: null;
        $loaded = true;
    }

    return $user;
}

function require_login(): array
{
    $user = current_user();
    if (! $user) {
        unset($_SESSION['user_id']);
        redirect('login');
    }
    if (isset($_SESSION['last_seen']) && time() - $_SESSION['last_seen'] > 3600) {
        $_SESSION = [];
        session_regenerate_id(true);
        flash('error', 'Phiên đăng nhập hết hạn. Vui lòng đăng nhập lại.');
        redirect('login');
    }
    $_SESSION['last_seen'] = time();

    return $user;
}

function require_role(string $role): array
{
    $user = require_login();
    if ($user['role'] !== $role) {
        abort_request(403, 'Bạn không có quyền thực hiện chức năng này.');
    }

    return $user;
}

function csrf_token(): string
{
    return $_SESSION['csrf'] ??= bin2hex(random_bytes(32));
}

function csrf_field(): string
{
    return '<input type="hidden" name="csrf" value="'.e(csrf_token()).'">';
}

function validate_csrf(): void
{
    $value = $_POST['csrf'] ?? '';
    if (! is_string($value) || ! hash_equals(csrf_token(), $value)) {
        abort_request(403, 'Phiên biểu mẫu không hợp lệ. Tải lại trang và thử lại.');
    }
}

function post(string $key): string
{
    $value = $_POST[$key] ?? '';

    return is_string($value) ? trim($value) : '';
}

function id_param(string $name = 'id', bool $fromPost = false): int
{
    $value = ($fromPost ? $_POST : $_GET)[$name] ?? '';
    $id = filter_var($value, FILTER_VALIDATE_INT, ['options' => ['min_range' => 1]]);
    if ($id === false) {
        abort_request(400, 'Mã dữ liệu không hợp lệ.');
    }

    return (int) $id;
}

function flash(string $type, string $message): void
{
    $_SESSION['flash'][] = ['type' => $type, 'message' => $message];
}

function fail(string $message): never
{
    throw new InvalidArgumentException($message);
}

function text_length(string $value, int $min, int $max, string $label): void
{
    $length = mb_strlen($value);
    if ($length < $min || $length > $max) {
        fail("$label phải từ $min đến $max ký tự.");
    }
}

function validate_contact(string $email, string $phone): void
{
    if (strlen($email) > 190 || ! filter_var($email, FILTER_VALIDATE_EMAIL)) {
        fail('Email không hợp lệ.');
    }
    if (! preg_match('/^\+?[0-9]{9,15}$/D', $phone)) {
        fail('Số điện thoại gồm 9–15 chữ số, có thể bắt đầu bằng dấu +.');
    }
}

function validate_password(string $password): void
{
    if (strlen($password) < 8 || strlen($password) > 72 || ! preg_match('/[a-z]/', $password) || ! preg_match('/[A-Z]/', $password) || ! preg_match('/[0-9]/', $password) || ! preg_match('/[^a-zA-Z0-9]/', $password)) {
        fail('Mật khẩu cần 8–72 byte, gồm chữ hoa, chữ thường, số và ký tự đặc biệt.');
    }
}

function initials(string $name): string
{
    $parts = preg_split('/\s+/u', trim($name));

    return mb_strtoupper(mb_substr($parts[0], 0, 1).(count($parts) > 1 ? mb_substr(end($parts), 0, 1) : ''));
}

function date_vi(string $value): string
{
    return date('d/m/Y H:i', strtotime($value));
}

function file_size_label(int $bytes): string
{
    return $bytes >= 1048576 ? round($bytes / 1048576, 1).' MB' : max(1, (int) ceil($bytes / 1024)).' KB';
}

function fetch_or_404(string $table, int $id): array
{
    // Table names are supplied by the application's fixed route handlers only.
    if (! in_array($table, ['users', 'messages', 'assignments', 'challenges'], true)) {
        throw new LogicException('Unknown table');
    }

    return query("SELECT * FROM $table WHERE id = ?", [$id])->fetch() ?: abort_request(404, 'Không tìm thấy dữ liệu.');
}
