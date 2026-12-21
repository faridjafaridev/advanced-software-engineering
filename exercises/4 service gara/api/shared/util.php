<?php
/**
 * api/shared/util.php — ابزارهای کوچک و مشترک بین همه‌ی سرویس‌ها (Reusability)
 */

/** ارقام فارسی/عربی را به انگلیسی تبدیل می‌کند (کاربر ممکن است با کیبورد فارسی تایپ کند) */
function normalize_digits($s)
{
    $fa = array('۰', '۱', '۲', '۳', '۴', '۵', '۶', '۷', '۸', '۹', '٠', '١', '٢', '٣', '٤', '٥', '٦', '٧', '٨', '٩', '٫');
    $en = array('0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '.');
    return str_replace($fa, $en, (string)$s);
}

/** آدرس پایه‌ی برنامه، مثل https://shop.sae22.ir (از روی همین درخواست محاسبه می‌شود؛ نیازی به تنظیم دستی نیست) */
function app_base_url()
{
    $https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
          || (isset($_SERVER['HTTP_X_FORWARDED_PROTO']) && $_SERVER['HTTP_X_FORWARDED_PROTO'] === 'https')
          || (isset($_SERVER['SERVER_PORT']) && (int)$_SERVER['SERVER_PORT'] === 443);
    $host   = isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : 'localhost';
    $script = str_replace('\\', '/', isset($_SERVER['SCRIPT_NAME']) ? $_SERVER['SCRIPT_NAME'] : '');
    // مسیر /api/<سرویس>/<فایل>.php را حذف می‌کنیم تا ریشه‌ی برنامه (شاید داخل یک زیرپوشه) باقی بماند
    $root = preg_replace('#/api(/[a-z]+)?/[^/]+\.php$#', '', $script);
    return ($https ? 'https' : 'http') . '://' . $host . $root;
}

/** آدرس کامل یک منبع در یک سرویس: service_url('catalog', '/products/3') */
function service_url($service, $path)
{
    return app_base_url() . '/api/' . $service . ($path === '' ? '/' : $path);
}

/** پوشه‌ی ذخیره‌ی داده‌ها (هر سرویس داده‌ی خودش را در یک فایل جدا نگه می‌دارد) */
function data_dir()
{
    return __DIR__ . '/../../data';
}

/** آیا $hay شامل $needle است؟ (بدون حساسیت به حروف) */
function str_has($hay, $needle)
{
    return function_exists('mb_stripos') ? mb_stripos($hay, $needle, 0, 'UTF-8') !== false : stripos($hay, $needle) !== false;
}
