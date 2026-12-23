<?php
/** api/lib/util.php — ابزارهای کوچک مشترک */

/** زمان فعلی به‌صورت ISO 8601 (UTC)، مثل 2026-12-21T10:30:00Z */
function ls_now()
{
    return gmdate('Y-m-d\TH:i:s\Z');
}

/** آدرس پایه‌ی سایت، مثل https://link.sae22.ir (از خود درخواست محاسبه می‌شود؛ نیازی به تنظیم دستی نیست) */
function ls_base_url()
{
    $https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
          || (isset($_SERVER['HTTP_X_FORWARDED_PROTO']) && $_SERVER['HTTP_X_FORWARDED_PROTO'] === 'https')
          || (isset($_SERVER['SERVER_PORT']) && (int)$_SERVER['SERVER_PORT'] === 443);
    $host   = isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : 'localhost';
    $script = str_replace('\\', '/', isset($_SERVER['SCRIPT_NAME']) ? $_SERVER['SCRIPT_NAME'] : '');
    // مسیر /api/v1/index.php یا /redirect.php را حذف می‌کنیم تا ریشه‌ی برنامه (شاید یک زیرپوشه) بماند
    $root = preg_replace('#/(api/(v1/)?[^/]+|[^/]+)\.php$#', '', $script);
    return ($https ? 'https' : 'http') . '://' . $host . $root;
}

/** آدرس کوتاه یک کد: https://دامنه/s/abc123 */
function ls_short_url($code)
{
    return ls_base_url() . '/s/' . $code;
}

/** IP کاربر (برای محدودیت نرخ). خودِ IP ذخیره نمی‌شود؛ فقط هش آن */
function ls_client_ip()
{
    return isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : 'unknown';
}

/** هش کوتاه یک رشته (برای نام فایل‌ها و شناسه‌های بی‌نام) */
function ls_short_hash($s)
{
    return substr(hash('sha256', $s), 0, 16);
}

/** رشته‌ی تصادفی امن از حروف و ارقام (base62) */
function ls_random_code($length)
{
    $alphabet = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789';   // حروف شبیه (0 O l 1 I) حذف شده‌اند
    $out = '';
    for ($i = 0; $i < $length; $i++) {
        $out .= $alphabet[random_int(0, strlen($alphabet) - 1)];
    }
    return $out;
}
