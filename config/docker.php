<?php

declare(strict_types=1);

return [
    'db_host' => 'db',
    'db_port' => 3306,
    'db_name' => 'challenge1',
    'db_user' => 'challenge1',
    'db_password' => getenv('DB_PASSWORD'),
    'base_path' => '',
    'storage_path' => dirname(__DIR__).'/storage',
    'cookie_secure' => getenv('COOKIE_SECURE') === 'true',
    'app_name' => 'Lớp Mình',
];
