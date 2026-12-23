<?php
/**
 * redirect.php — «لینک کوتاه» اینجا کار می‌کند:  GET /s/{code}
 * (قانون بازنویسی در .htaccess ریشه، /s/abc123 را به redirect.php?code=abc123 می‌فرستد)
 *
 *   لینک موجود و معتبر ← کلیک ثبت می‌شود و کاربر با 302 به مقصد می‌رود
 *   لینک منقضی          ← 410 Gone      لینک ناموجود ← 404
 */
require_once __DIR__ . '/api/lib/bootstrap.php';

/** صفحه‌ی خطای ساده‌ی فارسی */
function ls_error_page($status, $title, $text)
{
    http_response_code($status);
    header('Content-Type: text/html; charset=utf-8');
    echo '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><title>' . htmlspecialchars($title, ENT_QUOTES, 'UTF-8') . '</title>'
       . '<style>body{font-family:Tahoma,sans-serif;max-width:480px;margin:80px auto;padding:0 16px;color:#222}a{color:#0b5fa5}</style></head><body>'
       . '<h2>' . htmlspecialchars($title, ENT_QUOTES, 'UTF-8') . '</h2><p>' . htmlspecialchars($text, ENT_QUOTES, 'UTF-8') . '</p><p><a href="./">بازگشت به صفحه‌ی اصلی</a></p></body></html>';
    exit;
}

$code = isset($_GET['code']) ? (string)$_GET['code'] : '';
$link = preg_match('/^[A-Za-z0-9_-]{1,64}$/', $code) ? ls_find($code) : null;

if ($link === null) { ls_error_page(404, 'لینک پیدا نشد', 'این لینک کوتاه وجود ندارد یا حذف شده است.'); }
if (ls_expired($link)) { ls_error_page(410, 'لینک منقضی شده است', 'مدت اعتبار این لینک به پایان رسیده است.'); }

// فقط درخواست GET کلیک حساب می‌شود (HEAD و ربات‌های پیش‌نمایش شمارش نمی‌شوند)
if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    $ref = isset($_SERVER['HTTP_REFERER']) ? parse_url($_SERVER['HTTP_REFERER'], PHP_URL_HOST) : '';
    ls_record_click($link['code'], is_string($ref) ? substr(strtolower($ref), 0, 100) : '');
}
header('Cache-Control: no-store');
header('Location: ' . $link['url'], true, 302);
exit;
