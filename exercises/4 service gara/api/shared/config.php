<?php
/**
 * api/shared/config.php — تنظیمات مشترک (فقط اگر روی هاست مشکلی پیش آمد لازم است دست بزنی)
 *
 * سرویس سفارش برای صدا زدن سه سرویس دیگر، یک درخواست HTTP به همین دامنه می‌فرستد.
 *  - اگر تست‌های api/tests.php خطای SSL/گواهی دادند، SHOP_VERIFY_TLS را false کن.
 *  - اگر هاست پاسخ دیر می‌دهد، SHOP_HTTP_TIMEOUT (ثانیه) را زیاد کن.
 */
define('SHOP_VERIFY_TLS', true);
define('SHOP_HTTP_TIMEOUT', 8);
