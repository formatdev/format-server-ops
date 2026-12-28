ARG APP_BASE
FROM php:8.3.38-apache-trixie@sha256:4789c3a2f137171ed7b77c76e48abf1f85ed1055226f332afa2f700825e856d5 AS runtime
FROM ${APP_BASE}

ENV PHP_VERSION=8.3.38 \
    PHP_URL=https://www.php.net/distributions/php-8.3.38.tar.xz \
    PHP_SHA256=c66ae4a604629c44af9a702a60961053cbc989c3b1796c5d8f525a5a8f0ea415
LABEL lu.format.security.php-version="8.3.38" \
      lu.format.security.advisories="CVE-2026-151113 CVE-2026-150630"

# Replace PHP-owned files without replacing site extensions or configuration.
COPY --from=runtime /usr/local/bin/php /usr/local/bin/php-config /usr/local/bin/phpize /usr/local/bin/
COPY --from=runtime /usr/local/include/php/ /usr/local/include/php/
COPY --from=runtime /usr/local/lib/php/build/ /usr/local/lib/php/build/
COPY --from=runtime /usr/local/lib/php/extensions/ /usr/local/lib/php/extensions/
COPY --from=runtime /usr/local/etc/php/php.ini-development /usr/local/etc/php/php.ini-production /usr/local/etc/php/
COPY --from=runtime /usr/lib/apache2/modules/libphp.so /usr/lib/apache2/modules/libphp.so
COPY --from=runtime /usr/src/php.tar.xz /usr/src/php.tar.xz

RUN test "$(php -r 'echo PHP_VERSION;')" = "$PHP_VERSION" \
    && printf '%s  %s\n' "$PHP_SHA256" /usr/src/php.tar.xz | sha256sum -c - \
    && apache2ctl -t \
    && ! ldd /usr/local/bin/php /usr/lib/apache2/modules/libphp.so | grep -q 'not found'
