<?php
/**
 * api.php — «دروازه‌ی API» (API Gateway): تنها نقطه‌ی ورود همه‌ی سرویس‌ها
 *
 * مسیر هر درخواست:
 *   ۱) بررسی نسخه  ۲) احراز هویت (کلید API)  ۳) محدودیت نرخ
 *   ۴) پیدا کردن سرویس در رجیستری  ۵) اعتبارسنجی پارامترها  ۶) اجرا  ۷) پاسخ + لاگ
 *
 * نمونه‌ها:
 *   api.php?action=registry                    ← کشف سرویس‌ها (Service Discovery)
 *   api.php?action=openapi                     ← قرارداد سرویس (OpenAPI)
 *   api.php?action=health                      ← سلامت سرویس
 *   api.php?action=changelog                   ← تاریخچه‌ی تغییرات
 *   api.php?action=words&n=1250000             ← فراخوانی سرویس (نسخه‌ی پیش‌فرض)
 *   api.php?v=1&action=words&n=1250000         ← همان سرویس با خروجی ساده‌ی نسخه ۱
 *   با آدرس زیبا (اگر mod_rewrite فعال باشد):  /v2/words?n=1250000
 *   کلید API: هدر X-API-Key یا پارامتر key
 */

declare(strict_types=1);
require_once __DIR__ . '/lib/services.php';
require_once __DIR__ . '/lib/registry.php';
require_once __DIR__ . '/lib/middleware.php';
require_once __DIR__ . '/lib/changelog.php';

// ---- هدرهای عمومی (JSON، UTF-8، CORS) ----
header('Content-Type: application/json; charset=utf-8');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Headers: X-API-Key, Content-Type');
header('Access-Control-Expose-Headers: X-Request-Id, X-RateLimit-Limit, X-RateLimit-Remaining');

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
if ($method === 'OPTIONS') {            // درخواست pre-flight مرورگر
    http_response_code(204);
    exit;
}

// ---- زمینه‌ی درخواست (برای لاگ و پاسخ) ----
$action  = strtolower(trim((string)($_GET['action'] ?? '')));
$version = (int)($_GET['v'] ?? config('default_version'));
$ctx = [
    'start'      => microtime(true),
    'request_id' => bin2hex(random_bytes(4)),
    'service'    => $action !== '' ? $action : 'registry',
    'version'    => $version,
    'client'     => '-',
];

// ---- ۱) بررسی روش و نسخه ----
if ($method !== 'GET' && $method !== 'HEAD') {
    finish($ctx, false, 'فقط روش GET پشتیبانی می‌شود', 405);
}
if (!in_array($version, config('supported_versions'), true)) {
    $ctx['version'] = (int)config('default_version');
    finish($ctx, false, 'نسخه‌ی پشتیبانی‌نشده. نسخه‌های مجاز: ' . implode(', ', config('supported_versions')), 400);
}

// ---- ۲) احراز هویت ----
$identity      = authenticate();
$ctx['client'] = $identity['id'];
if (!$identity['ok']) {
    finish($ctx, false, 'کلید API نامعتبر است یا ارسال نشده است', 401);
}

// ---- ۳) محدودیت نرخ ----
$rl = rate_limit($identity);
header('X-RateLimit-Limit: ' . $rl['limit']);
header('X-RateLimit-Remaining: ' . $rl['remaining']);
if (!$rl['allowed']) {
    header('Retry-After: ' . max(1, $rl['reset'] - time()));
    finish($ctx, false, 'تعداد درخواست‌ها بیش از حد مجاز است؛ کمی بعد دوباره تلاش کنید', 429);
}

// ---- سرویس‌های سیستمی (کشف، قرارداد، سلامت) ----
if ($action === '' || $action === 'registry') {
    finish($ctx, true, [
        'name'     => 'Persian Utility Service',
        'versions' => config('supported_versions'),
        'services' => public_catalog(),
    ]);
}
if ($action === 'openapi') {
    $https  = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off')
              || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https');
    $base   = ($https ? 'https' : 'http') . '://' . ($_SERVER['HTTP_HOST'] ?? 'localhost');
    finish($ctx, true, openapi_spec($base));
}
// تاریخچه‌ی تغییرات (برای تب «تغییرات» در React)
if ($action === 'changelog') {
    finish($ctx, true, changelog());
}
if ($action === 'health') {
    finish($ctx, true, ['status' => 'ok', 'app_version' => config('app_version'), 'php' => PHP_VERSION, 'time' => gmdate('c')]);
}

// ---- ۴) پیدا کردن سرویس در رجیستری ----
$registry = service_registry();
if (!isset($registry[$action])) {
    finish($ctx, false, "سرویس «{$action}» وجود ندارد. فهرست سرویس‌ها: api.php?action=registry", 404);
}
$svc = $registry[$action];
if ($version < $svc['min_version']) {
    finish($ctx, false, "این سرویس از نسخه {$svc['min_version']} به بعد موجود است", 404);
}

// ---- ۵) اعتبارسنجی و پاک‌سازی پارامترها ----
$params  = [];
$missing = [];
foreach ($svc['params'] as $def) {
    $raw = (isset($_GET[$def['name']]) && is_string($_GET[$def['name']])) ? trim($_GET[$def['name']]) : '';
    if ($raw === '') {
        if ($def['required']) { $missing[] = $def['name']; }
        continue;                                   // پارامتر اختیاریِ خالی: ارسال نمی‌شود
    }
    $params[$def['name']] = normalize_digits($raw);   // ارقام فارسی → انگلیسی
}
if ($missing) {
    finish($ctx, false, 'پارامترهای ضروری ارسال نشده: ' . implode('، ', $missing), 400);
}

// ---- ۶) اجرای سرویس و ۷) پاسخ ----
try {
    $result = ($svc['handler'])($params);
    finish($ctx, true, $result);
} catch (InvalidArgumentException $e) {      // خطای ورودی کاربر
    finish($ctx, false, $e->getMessage(), 400);
} catch (Throwable $e) {                     // خطای غیرمنتظره (جزئیات را به کاربر نشان نمی‌دهیم)
    finish($ctx, false, 'خطای داخلی سرور', 500);
}
