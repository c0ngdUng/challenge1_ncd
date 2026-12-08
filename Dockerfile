FROM php:8.4-apache
RUN apt-get update && apt-get install -y --no-install-recommends libonig-dev \
    && docker-php-ext-install pdo_mysql mbstring \
    && a2enmod headers && rm -rf /var/lib/apt/lists/*
ENV APACHE_DOCUMENT_ROOT=/var/www/html/public
RUN sed -ri 's!/var/www/html!/var/www/html/public!g' /etc/apache2/sites-available/*.conf /etc/apache2/apache2.conf
COPY . /var/www/html/
COPY config/environment.php /var/www/html/config/local.php
RUN mkdir -p /var/www/html/storage && chown -R www-data:www-data /var/www/html/storage
COPY docker/uploads.ini /usr/local/etc/php/conf.d/uploads.ini
RUN sed -i 's/\r$//' /var/www/html/docker/start-web.sh \
    && chmod +x /var/www/html/docker/start-web.sh
EXPOSE 80
CMD ["/var/www/html/docker/start-web.sh"]
