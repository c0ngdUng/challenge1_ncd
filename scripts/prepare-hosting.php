<?php

declare(strict_types=1);

// CLI only. Install only into a completely empty DB, with explicit opt-in.
if (PHP_SAPI !== 'cli') {
    http_response_code(404);
    exit;
}

$root = dirname(__DIR__);
require $root.'/app/bootstrap.php';
set_exception_handler(static function (Throwable $error): void {
    fwrite(STDERR, 'Hosting initialization failed: '.get_class($error).'. Check configuration and database connectivity.'.PHP_EOL);
    exit(1);
});
for ($attempt = 0; ; $attempt++) {
    try {
        $tables = query('SHOW TABLES')->fetchAll(PDO::FETCH_COLUMN);
        break;
    } catch (PDOException $error) {
        if ($attempt >= 29) {
            throw $error;
        }
        sleep(2);
    }
}
if ($tables === []) {
    if (getenv('INITIALIZE_EMPTY_DATABASE') !== 'true') {
        fwrite(STDERR, "Empty database. Run setup.php or enable INITIALIZE_EMPTY_DATABASE.\n");
        exit(1);
    }
    // setup.php includes the bootstrap itself; use a separate CLI process.
    passthru(escapeshellarg(PHP_BINARY).' '.escapeshellarg($root.'/scripts/setup.php'), $status);
    if ($status !== 0) {
        exit($status);
    }
} else {
    $expected = ['users', 'messages', 'assignments', 'submissions', 'challenges', 'login_attempts', 'guess_attempts'];
    if (array_diff($expected, $tables) !== []) {
        fwrite(STDERR, "Incomplete schema. Startup stopped; existing data was preserved.\n");
        exit(1);
    }
    echo "Existing classroom database preserved.\n";
}

foreach (['assignments', 'submissions', 'challenges'] as $group) {
    storage_dir($group);
}
