<?php

declare(strict_types=1);

function storage_dir(string $group): string
{
    if (! in_array($group, ['assignments', 'submissions', 'challenges'], true)) {
        throw new LogicException('Unknown storage group');
    }
    $path = rtrim(config('storage_path'), '/\\').'/'.$group;
    if (! is_dir($path) && ! mkdir($path, 0700, true) && ! is_dir($path)) {
        throw new RuntimeException('Storage unavailable');
    }

    return $path;
}

function validated_upload(bool $challenge = false): array
{
    $file = $_FILES['file'] ?? null;
    if (! $file || ! is_scalar($file['error'] ?? null) || $file['error'] !== UPLOAD_ERR_OK) {
        fail('Vui lòng chọn file hợp lệ, tối đa '.($challenge ? '1 MB.' : '10 MB.'));
    }
    if (! is_uploaded_file($file['tmp_name'])) {
        fail('Nguồn file tải lên không hợp lệ.');
    }
    $limit = $challenge ? 1048576 : 10485760;
    $size = filesize($file['tmp_name']);
    if ($size === false || $size < 1 || $size > $limit) {
        fail('File rỗng hoặc vượt dung lượng cho phép.');
    }
    $name = basename(str_replace('\\', '/', (string) $file['name']));
    if (mb_strlen($name) > 200 || preg_match('/[\x00-\x1F\x7F]/', $name)) {
        fail('Tên file không hợp lệ hoặc quá dài.');
    }
    $ext = strtolower(pathinfo($name, PATHINFO_EXTENSION));
    $mime = (new finfo(FILEINFO_MIME_TYPE))->file($file['tmp_name']);
    $allowed = [
        'txt' => ['text/plain'],
        'pdf' => ['application/pdf'],
        'zip' => ['application/zip', 'application/x-zip-compressed'],
        'docx' => ['application/zip', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'],
        'png' => ['image/png'],
        'jpg' => ['image/jpeg'],
        'jpeg' => ['image/jpeg'],
    ];
    if (! isset($allowed[$ext]) || ! in_array($mime, $allowed[$ext], true) || ($challenge && $ext !== 'txt')) {
        fail($challenge ? 'Challenge chỉ nhận file TXT văn bản UTF-8.' : 'Chỉ nhận TXT, PDF, DOCX, ZIP, PNG, JPG đúng định dạng.');
    }
    if ($ext === 'txt') {
        $content = file_get_contents($file['tmp_name']);
        if (! mb_check_encoding($content, 'UTF-8') || str_contains($content, "\0")) {
            fail('File TXT phải là văn bản UTF-8 hợp lệ.');
        }
    }
    if ($challenge && ! preg_match('/^[a-zA-Z0-9]+(?: [a-zA-Z0-9]+)*\.txt$/D', $name)) {
        fail('Tên file TXT phải không dấu; mỗi từ cách nhau đúng một khoảng trắng. Ví dụ: ten bai tho.txt');
    }

    return ['tmp' => $file['tmp_name'], 'name' => $name, 'size' => $size, 'mime' => $mime, 'ext' => $ext];
}

function save_upload(string $group): array
{
    $file = validated_upload();
    $key = bin2hex(random_bytes(20)).'.'.$file['ext'];
    $path = storage_dir($group).'/'.$key;
    if (! move_uploaded_file($file['tmp'], $path)) {
        throw new RuntimeException('Upload failed');
    }
    @chmod($path, 0600);

    return ['original_name' => $file['name'], 'storage_key' => $key, 'mime_type' => $file['mime'], 'file_size' => $file['size']];
}

function delete_upload(string $group, string $key): void
{
    if (! preg_match('/^[a-f0-9]{40}\.[a-z0-9]+$/D', $key)) {
        throw new LogicException('Invalid storage key');
    }
    $path = storage_dir($group).'/'.$key;
    if (is_file($path) && ! unlink($path)) {
        error_log('Classroom: could not remove obsolete upload');
    }
}

function challenge_directory(string $key): string
{
    if (! preg_match('/^[a-f0-9]{32}$/D', $key)) {
        throw new LogicException('Invalid challenge key');
    }

    return storage_dir('challenges').'/'.$key;
}

function challenge_file(string $key): string
{
    $files = glob(challenge_directory($key).'/*.txt') ?: [];
    if (count($files) !== 1 || ! is_file($files[0]) || is_link($files[0])) {
        throw new RuntimeException('Challenge file unavailable');
    }

    return $files[0];
}

function remove_challenge_directory(string $key): void
{
    $directory = challenge_directory($key);
    foreach (glob($directory.'/*.txt') ?: [] as $path) {
        if (is_file($path)) {
            unlink($path);
        }
    }
    if (is_dir($directory)) {
        rmdir($directory);
    }
}

function download_file(): never
{
    require_login();
    $kind = $_GET['kind'] ?? '';
    $id = id_param();
    if ($kind === 'assignment') {
        $file = query('SELECT * FROM assignments WHERE id = ?', [$id])->fetch();
        $group = 'assignments';
    } elseif ($kind === 'submission') {
        require_role('teacher');
        $file = query('SELECT * FROM submissions WHERE id = ?', [$id])->fetch();
        $group = 'submissions';
    } else {
        abort_request(404, 'Không tìm thấy tài liệu.');
    }
    if (! $file || ! preg_match('/^[a-f0-9]{40}\.[a-z0-9]+$/D', $file['storage_key'])) {
        abort_request(404, 'Không tìm thấy tài liệu.');
    }
    $path = storage_dir($group).'/'.$file['storage_key'];
    if (! is_file($path)) {
        abort_request(404, 'File không còn tồn tại.');
    }
    header('Content-Type: application/octet-stream');
    header('Content-Disposition: attachment; filename="download.'.pathinfo($path, PATHINFO_EXTENSION).'"; filename*=UTF-8\'\''.rawurlencode($file['original_name']));
    header('Content-Length: '.filesize($path));
    session_write_close();
    readfile($path);
    exit;
}
