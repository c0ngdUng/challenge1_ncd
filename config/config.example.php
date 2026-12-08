<?php

declare(strict_types=1);

// Copy to local.php. Never commit real production credentials.
return [
    'db_host' => '127.0.0.1',
    'db_port' => 3306,
    'db_name' => 'challenge1',
    'db_user' => 'challenge1',
    'db_password' => 'CHANGE_ME',
    'base_path' => '', // For example /challenge1 when installed in a subdirectory.
    'storage_path' => dirname(__DIR__).'/storage',
    'cookie_secure' => true, // false ONLY for local HTTP preview.
    'trust_railway_proxy' => false, // Enable only behind Railway HTTP ingress.
    'app_name' => 'Lớp Mình',
];
