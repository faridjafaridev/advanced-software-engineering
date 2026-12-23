<?php
/**
 * api/lib/config.php — تنظیمات مرکزی سرویس «ShortLink» (کوتاه‌کننده‌ی نشانی)
 * همه‌ی عددهای قابل‌تنظیم اینجا هستند تا در کد پراکنده نباشند (قانون: «عدد جادویی» ننویس).
 */
define('LS_VERSION', '1.0.0');                       // نسخه‌ی سرویس (در پاسخ /health و مستندات)
define('LS_DATA_DIR', __DIR__ . '/../../data');      // پوشه‌ی ذخیره‌ی داده‌ها (از بیرون بسته است)

define('LS_RATE_PER_MINUTE', 60);       // سقف درخواست هر کلید API در هر دقیقه
define('LS_KEYS_PER_IP_PER_HOUR', 10);   // سقف ساخت کلید جدید از هر IP در هر ساعت (ضد سوءاستفاده)
define('LS_MAX_LINKS_PER_KEY', 500);    // سقف تعداد لینک فعال برای هر کلید
define('LS_MAX_URL_LENGTH', 2048);      // حداکثر طول نشانی مقصد
define('LS_CODE_LENGTH', 6);            // طول کد تصادفی لینک کوتاه
define('LS_MAX_TTL_DAYS', 365);         // حداکثر مدت انقضا (روز)

/** کدهایی که نمی‌توانند به‌عنوان alias انتخاب شوند (با مسیرهای خود سایت تداخل دارند) */
function ls_reserved_aliases()
{
    return array('api', 'docs', 'assets', 'admin', 'data', 'sdk', 'tests', 's', 'index', 'developers', 'stats');
}
