<?php

declare(strict_types=1);

// CLI only. Refuses an existing schema; never overwrites user data.
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}
require dirname(__DIR__).'/app/bootstrap.php';
if (query("SHOW TABLES LIKE 'users'")->fetch()) {
    fwrite(STDERR, "Database already contains users. Use a NEW empty database.\n");
    exit(1);
}
$schema = file_get_contents(ROOT.'/database/schema.sql');
db()->exec($schema);
db()->beginTransaction();
try {
    foreach ([
        ['teacher1', 'Nguyễn Minh Anh', 'teacher1@example.com', '0901000001', 'teacher'],
        ['teacher2', 'Trần Hoàng Nam', 'teacher2@example.com', '0901000002', 'teacher'],
        ['student1', 'Lê Phương Linh', 'student1@example.com', '0902000001', 'student'],
        ['student2', 'Phạm Đức Huy', 'student2@example.com', '0902000002', 'student'],
    ] as [$username, $name, $email, $phone, $role]) {
        query('INSERT INTO users (username, password_hash, full_name, email, phone, role) VALUES (?, ?, ?, ?, ?, ?)', [$username, password_hash('123456a@A', PASSWORD_DEFAULT), $name, $email, $phone, $role]);
    }
    db()->commit();
} catch (Throwable $error) {
    db()->rollBack();
    throw $error;
}
foreach (['assignments', 'submissions', 'challenges'] as $group) {
    storage_dir($group);
}
echo "Schema and four required accounts created. Password: 123456a@A\n";
