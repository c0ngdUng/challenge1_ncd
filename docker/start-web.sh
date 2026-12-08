#!/bin/sh
set -eu

web_port="${PORT:-80}"
case "$web_port" in
    ''|*[!0-9]*) echo 'PORT must be an integer.' >&2; exit 1 ;;
esac
if [ "$web_port" -lt 1 ] || [ "$web_port" -gt 65535 ]; then
    echo 'PORT must be between 1 and 65535.' >&2
    exit 1
fi

sed -i "s/^Listen [0-9][0-9]*$/Listen $web_port/" /etc/apache2/ports.conf
sed -i "s/<VirtualHost \*:[0-9][0-9]*>/<VirtualHost *:$web_port>/" /etc/apache2/sites-available/000-default.conf

# mod_php requires prefork; leave exactly one Apache process module enabled.
a2dismod mpm_event mpm_worker >/dev/null
a2enmod mpm_prefork >/dev/null

# Volumes are mounted after the image is built; set permissions at startup.
php /var/www/html/scripts/prepare-hosting.php
storage_path="${STORAGE_PATH:-/var/www/html/storage}"
chown -R www-data:www-data "$storage_path"
chmod 700 "$storage_path"

exec apache2-foreground
