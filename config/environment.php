<?php

declare(strict_types=1);

// Container configuration. Values are supplied at runtime, never at image build.
$required = static function (string $name): string {
    $value = getenv($name);
    if ($value === false || $value === '') {
        throw new RuntimeException('Missing required environment variable: '.$name);
    }

    return $value;
};

return [
    'db_host' => $required('DB_HOST'),
    'db_port' => (int) (getenv('DB_PORT') ?: 3306),
    'db_name' => $required('DB_NAME'),
    'db_user' => $required('DB_USER'),
    'db_password' => $required('DB_PASSWORD'),
    'base_path' => '',
    'storage_path' => getenv('STORAGE_PATH') ?: dirname(__DIR__).'/storage',
    'cookie_secure' => getenv('COOKIE_SECURE') !== 'false',
    'trust_railway_proxy' => getenv('TRUST_RAILWAY_PROXY') === 'true',
    'app_name' => 'Lớp Mình',
];
