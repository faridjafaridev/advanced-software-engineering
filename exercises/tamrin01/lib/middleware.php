<?php
/**
 * lib/middleware.php — لایه‌ی «دروازه» (Gateway): امنیت، محدودیت نرخ، لاگ و قالب پاسخ
 * این‌ها مسائل «مشترک» همه‌ی سرویس‌ها هستند و جدا از منطق هر سرویس نگهداری می‌شوند.
 */

declare(strict_types=1);

/** خواندن تنظیمات از config.php (فقط یک بار بارگذاری می‌شود) */
function config(?string $key = null)
{
    static $cfg = null;
    if ($cfg === null) {
        $cfg = require __DIR__ . '/../config.php';
    }
    return $key === null ? $cfg : ($cfg[$key] ?? null);
}

/** مسیر پوشه‌ی داده؛ اگر نبود ساخته می‌شود */
function data_dir(): string
{
    $d = config('data_dir');
    if (!is_dir($d)) {
        @mkdir($d, 0755, true);
    }
    return $d;
}

/** خواندن یک هدر HTTP (مثلاً X-API-Key) */
function request_header(string $name): ?string
{
    $k = 'HTTP_' . strtoupper(str_replace('-', '_', $name));
    return $_SERVER[$k] ?? null;
}

/**
 * احراز هویت با کلید API (هدر X-API-Key یا پارامتر key).
 * خروجی: ['id' => شناسه‌ی مشتری، 'role' => نقش، 'ok' => مجاز بودن]
 */
function authenticate(): array
{
    $key  = request_header('X-API-Key') ?? ($_GET['key'] ?? '');
    $keys = config('api_keys');

    if (is_string($key) && $key !== '') {
        if (isset($keys[$key])) {
            return ['id' => 'key:' . $keys[$key]['name'], 'role' => $keys[$key]['role'], 'ok' => true];
        }
        return ['id' => 'invalid-key', 'role' => 'none', 'ok' => false];   // کلید اشتباه
    }
    if (config('require_key')) {
        return ['id' => 'no-key', 'role' => 'none', 'ok' => false];        // کلید اجباری است
    }
    // بدون کلید: ناشناس، بر اساس IP
    return ['id' => 'ip:' . ($_SERVER['REMOTE_ADDR'] ?? 'unknown'), 'role' => 'anonymous', 'ok' => true];
}

/**
 * محدودیت نرخ (Rate Limiting) به روش «پنجره‌ی ثابت»؛ شمارنده در یک فایل کوچک ذخیره می‌شود.
 * خروجی: ['allowed', 'limit', 'remaining', 'reset']
 */
function rate_limit(array $identity): array
{
    $rl     = config('rate_limit');
    $limit  = $rl[$identity['role']] ?? $rl['anonymous'];
    $window = $rl['window'];
    $now    = time();
    $file   = data_dir() . '/rate_' . md5($identity['id']) . '.json';

    $fh = @fopen($file, 'c+');
    if (!$fh) {   // اگر نتوانستیم فایل بسازیم، سرویس را قطع نمی‌کنیم
        return ['allowed' => true, 'limit' => $limit, 'remaining' => $limit, 'reset' => $now + $window];
    }
    flock($fh, LOCK_EX);                                   // جلوگیری از تداخل درخواست‌های همزمان
    $st = json_decode((string)stream_get_contents($fh), true);
    if (!is_array($st) || ($now - (int)($st['start'] ?? 0)) >= $window) {
        $st = ['start' => $now, 'count' => 0];             // شروع پنجره‌ی جدید
    }
    $st['count']++;
    ftruncate($fh, 0);
    rewind($fh);
    fwrite($fh, json_encode($st));
    fflush($fh);
    flock($fh, LOCK_UN);
    fclose($fh);

    return [
        'allowed'   => $st['count'] <= $limit,
        'limit'     => $limit,
        'remaining' => max(0, $limit - $st['count']),
        'reset'     => $st['start'] + $window,
    ];
}

/** ثبت هر درخواست در فایل لاگ (یک خط JSON) — برای مانیتورینگ در stats.php */
function log_request(array $ctx, int $status): void
{
    $file = data_dir() . '/requests.log';
    if (is_file($file) && filesize($file) > config('log_max_bytes')) {
        @rename($file, $file . '.1');                       // چرخش لاگ
    }
    $line = json_encode([
        'time'       => gmdate('c'),
        'request_id' => $ctx['request_id'],
        'service'    => $ctx['service'],
        'version'    => $ctx['version'],
        'client'     => $ctx['client'],
        'status'     => $status,
        'ms'         => $ctx['ms'],
    ], JSON_UNESCAPED_UNICODE) . "\n";
    @file_put_contents($file, $line, FILE_APPEND | LOCK_EX);
}

/**
 * ارسال پاسخ نهایی و پایان اجرا.
 *  - نسخه ۱: خروجی ساده (فقط خود داده یا {"error": ...})
 *  - نسخه ۲: خروجی استاندارد {success, data, error, meta}
 */
function finish(array $ctx, bool $ok, $payload, int $status = 200): void
{
    $ms = round((microtime(true) - $ctx['start']) * 1000, 2);
    http_response_code($status);
    header('X-Request-Id: ' . $ctx['request_id']);

    if ($ctx['version'] === 1) {
        $out = $ok ? $payload : ['error' => $payload];
    } else {
        $out = [
            'success' => $ok,
            'data'    => $ok ? $payload : null,
            'error'   => $ok ? null : $payload,
            'meta'    => [
                'service'    => $ctx['service'],
                'version'    => $ctx['version'],
                'request_id' => $ctx['request_id'],
                'time_ms'    => $ms,
                'timestamp'  => gmdate('c'),
            ],
        ];
    }
    echo json_encode($out, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);

    $ctx['ms'] = $ms;
    log_request($ctx, $status);
    exit;
}
