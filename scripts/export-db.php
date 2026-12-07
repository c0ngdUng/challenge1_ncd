<?php

declare(strict_types=1);

if (PHP_SAPI !== 'cli') {
    exit;
}
require dirname(__DIR__).'/app/bootstrap.php';
// Reproducible seed export excludes upload data and all rate-limit records.
$out = "-- Four demo accounts; import AFTER schema.sql.\nSET NAMES utf8mb4;\n\n";
foreach (query('SELECT * FROM users ORDER BY id')->fetchAll() as $row) {
    $values = array_map(static fn ($value) => $value === null ? 'NULL' : db()->quote((string) $value), array_values($row));
    $out .= 'INSERT INTO users (`'.implode('`, `', array_keys($row)).'`) VALUES ('.implode(', ', $values).");\n";
}
file_put_contents(ROOT.'/database/seed.sql', $out);
echo "database/seed.sql written.\n";
