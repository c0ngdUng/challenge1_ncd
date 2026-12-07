<?php

declare(strict_types=1);

if (PHP_SAPI !== 'cli' || ! in_array('--allow-demo-writes', $argv, true)) {
    exit("CLI only; explicitly pass --allow-demo-writes for an isolated demo DB.\n");
}
require dirname(__DIR__).'/app/bootstrap.php';
if (config('db_host') !== '127.0.0.1' || ! str_starts_with(config('db_name'), 'challenge1')) {
    exit("Cleanup allowed only on a local challenge1 demo database.\n");
}
foreach (query("SELECT id, storage_key FROM assignments WHERE title LIKE 'ITEST %'")->fetchAll() as $row) {
    foreach (query('SELECT storage_key FROM submissions WHERE assignment_id = ?', [$row['id']])->fetchAll() as $file) {
        delete_upload('submissions', $file['storage_key']);
    }
    query('DELETE FROM assignments WHERE id = ?', [$row['id']]);
    delete_upload('assignments', $row['storage_key']);
}
foreach (query("SELECT id, storage_key FROM challenges WHERE title LIKE 'ITEST %'")->fetchAll() as $row) {
    query('DELETE FROM challenges WHERE id = ?', [$row['id']]);
    remove_challenge_directory($row['storage_key']);
}
query("DELETE FROM messages WHERE body LIKE 'ITEST %'");
query("DELETE FROM users WHERE username = 'itest_student' AND role = 'student'");
query('DELETE FROM login_attempts WHERE attempt_key = ?', [hash('sha256', 'itest_invalid|127.0.0.1')]);
echo "Tagged ITEST fixtures removed.\n";
