<?php
/**
 * api/lib/ratelimit.php — محدودیت نرخ (Rate Limiting) به روش «پنجره‌ی ثابت»
 * برای هر «سطل» (یک کلید API یا یک IP) تعداد درخواست‌های پنجره‌ی جاری شمرده می‌شود.
 */

/** ثبت یک درخواست در سطل. خروجی: [allowed, limit, remaining, reset(زمان یونیکس)] */
function ls_rate_hit($bucket, $limit, $windowSeconds)
{
    $file  = LS_DATA_DIR . '/rate/' . preg_replace('/[^a-zA-Z0-9_-]/', '', $bucket) . '.json';
    $store = new JsonStore($file, array('start' => 0, 'count' => 0));
    $now   = time();
    return $store->update(function (&$d) use ($limit, $windowSeconds, $now) {
        if ($now - (int)$d['start'] >= $windowSeconds) {      // پنجره‌ی جدید
            $d = array('start' => $now, 'count' => 0);
        }
        $d['count']++;
        return array('allowed' => $d['count'] <= $limit, 'limit' => $limit,
                     'remaining' => max(0, $limit - $d['count']), 'reset' => $d['start'] + $windowSeconds);
    });
}

/** اعمال سقف روی یک کلید API: هدرهای X-RateLimit-* را می‌گذارد و در صورت عبور از سقف خطای 429 می‌دهد */
function ls_rate_apply($keyId)
{
    $r = ls_rate_hit('key-' . $keyId, LS_RATE_PER_MINUTE, 60);
    Response::addHeader('X-RateLimit-Limit', (string)$r['limit']);
    Response::addHeader('X-RateLimit-Remaining', (string)$r['remaining']);
    Response::addHeader('X-RateLimit-Reset', (string)$r['reset']);
    if (!$r['allowed']) {
        Response::addHeader('Retry-After', (string)max(1, $r['reset'] - time()));
        throw new ApiError(429, 'rate_limited', 'تعداد درخواست‌ها از سقف مجاز گذشته است؛ کمی بعد دوباره تلاش کنید');
    }
}
