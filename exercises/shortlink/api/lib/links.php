<?php
/**
 * api/lib/links.php — منطق دامنه‌ی سرویس: اعتبارسنجی، ساخت، فهرست، حذف، ثبت کلیک و آمار
 * (همه‌ی قوانین کسب‌وکار اینجاست؛ لایه‌ی وب فقط آن‌ها را صدا می‌زند — جداسازی مسئولیت‌ها)
 *
 * رکورد یک لینک:
 *   code, url, owner(شناسه‌ی کلید), created_at, expires_at|null,
 *   clicks, last_click_at, daily{تاریخ=>تعداد}, referrers{میزبان=>تعداد}
 */

function ls_links_store()
{
    return new JsonStore(LS_DATA_DIR . '/links.json', array('links' => array(), 'seq' => 0));
}

/** اعتبارسنجی نشانی مقصد. خروجی: متن خطا یا null اگر درست بود */
function ls_validate_url($url, $selfHost = '')
{
    if (!is_string($url) || $url === '') { return 'نشانی مقصد الزامی است'; }
    if (strlen($url) > LS_MAX_URL_LENGTH) { return 'نشانی بیش از ' . LS_MAX_URL_LENGTH . ' نویسه است'; }
    if (preg_match('/[\x00-\x20\x7f]/', $url)) { return 'نشانی نباید فاصله یا نویسه‌ی کنترلی داشته باشد'; }
    $p = parse_url($url);
    if ($p === false || empty($p['scheme']) || empty($p['host'])) { return 'نشانی معتبر نیست (مثل https://example.com/page)'; }
    if (!in_array(strtolower($p['scheme']), array('http', 'https'), true)) { return 'فقط پروتکل http و https مجاز است'; }
    if (isset($p['user']) || isset($p['pass'])) { return 'نشانی نباید نام‌کاربری و رمز داشته باشد'; }
    if ($selfHost !== '' && strcasecmp($p['host'], $selfHost) === 0) { return 'کوتاه‌کردن نشانی‌های همین سرویس مجاز نیست (جلوگیری از حلقه)'; }
    return null;
}

/** اعتبارسنجی alias (نام دلخواه). خروجی: متن خطا یا null */
function ls_validate_alias($alias)
{
    if (!is_string($alias) || !preg_match('/^[A-Za-z0-9_-]{3,30}$/', $alias)) {
        return 'alias باید ۳ تا ۳۰ نویسه از حروف انگلیسی، ارقام، _ و - باشد';
    }
    if (in_array(strtolower($alias), ls_reserved_aliases(), true)) { return 'این alias رزرو شده است'; }
    return null;
}

/** ساخت لینک جدید. خروجی: رکورد لینک. خطاها: 409 (alias تکراری) ، 403 (سقف تعداد) */
function ls_create($owner, $url, $alias, $ttlDays)
{
    return ls_links_store()->update(function (&$d) use ($owner, $url, $alias, $ttlDays) {
        // سقف تعداد لینک برای هر کلید
        $count = 0;
        foreach ($d['links'] as $l) { if ($l['owner'] === $owner) { $count++; } }
        if ($count >= LS_MAX_LINKS_PER_KEY) {
            throw new ApiError(403, 'quota_exceeded', 'سقف ' . LS_MAX_LINKS_PER_KEY . ' لینک برای این کلید پر شده است');
        }
        if ($alias !== null) {
            if (isset($d['links'][$alias])) { throw new ApiError(409, 'alias_taken', 'این alias قبلاً استفاده شده است'); }
            $code = $alias;
        } else {
            do { $code = ls_random_code(LS_CODE_LENGTH); } while (isset($d['links'][$code]));   // تا یکتا شود
        }
        $d['seq'] = (isset($d['seq']) ? $d['seq'] : 0) + 1;      // شماره‌ی ترتیب (برای مرتب‌سازی قطعی؛ created_at ممکن است در یک ثانیه تکراری باشد)
        $link = array(
            'seq' => $d['seq'], 'code' => (string)$code, 'url' => $url, 'owner' => $owner, 'created_at' => ls_now(),
            'expires_at' => $ttlDays ? gmdate('Y-m-d\TH:i:s\Z', time() + $ttlDays * 86400) : null,
            'clicks' => 0, 'last_click_at' => null, 'daily' => array(), 'referrers' => array(),
        );
        $d['links'][$code] = $link;
        return $link;
    });
}

/** پیدا کردن لینک (برای هر کسی) یا null */
function ls_find($code)
{
    $d = ls_links_store()->read();
    return isset($d['links'][$code]) ? $d['links'][$code] : null;
}

/** لینکِ متعلق به این کلید، یا 404 (برای دیگران وجود لینک را فاش نمی‌کنیم) */
function ls_get_owned($owner, $code)
{
    $l = ls_find($code);
    if ($l === null || $l['owner'] !== $owner) { throw new ApiError(404, 'link_not_found', 'لینکی با این کد وجود ندارد'); }
    return $l;
}

/** فهرست لینک‌های یک کلید، جدیدترین اول. خروجی: [آیتم‌ها، تعداد کل] */
function ls_list($owner, $limit, $offset)
{
    $d = ls_links_store()->read();
    $mine = array();
    foreach ($d['links'] as $l) { if ($l['owner'] === $owner) { $mine[] = $l; } }
    usort($mine, function ($a, $b) { return $b['seq'] - $a['seq']; });   // جدیدترین اول
    return array(array_slice($mine, $offset, $limit), count($mine));
}

function ls_delete($owner, $code)
{
    ls_get_owned($owner, $code);   // 404 اگر مال این کلید نباشد
    ls_links_store()->update(function (&$d) use ($code) { unset($d['links'][$code]); return true; });
}

/** آیا لینک منقضی شده است؟ */
function ls_expired($link)
{
    return $link['expires_at'] !== null && strcmp($link['expires_at'], ls_now()) < 0;
}

/** ثبت یک کلیک (تاریخ و میزبان ارجاع‌دهنده). IP و User-Agent ذخیره نمی‌شود (حریم خصوصی) */
function ls_record_click($code, $referrerHost)
{
    ls_links_store()->update(function (&$d) use ($code, $referrerHost) {
        if (!isset($d['links'][$code])) { return false; }
        $l = &$d['links'][$code];
        $day = gmdate('Y-m-d');
        $l['clicks']++;
        $l['last_click_at'] = ls_now();
        $l['daily'][$day] = (isset($l['daily'][$day]) ? $l['daily'][$day] : 0) + 1;
        $ref = $referrerHost !== '' ? $referrerHost : 'direct';
        $l['referrers'][$ref] = (isset($l['referrers'][$ref]) ? $l['referrers'][$ref] : 0) + 1;
        // برای کوچک ماندن فایل: فقط ۶۰ روز اخیر و ۵۰ ارجاع‌دهنده‌ی برتر نگه داشته می‌شوند
        krsort($l['daily']); $l['daily'] = array_slice($l['daily'], 0, 60, true);
        arsort($l['referrers']); $l['referrers'] = array_slice($l['referrers'], 0, 50, true);
        return true;
    });
}

/** نمایش عمومی یک لینک (بدون فیلدهای داخلی مثل owner) */
function ls_present($l)
{
    return array(
        'code' => $l['code'], 'short_url' => ls_short_url($l['code']), 'url' => $l['url'],
        'created_at' => $l['created_at'], 'expires_at' => $l['expires_at'], 'clicks' => $l['clicks'],
        '_links' => array(
            'self'  => array('href' => ls_base_url() . '/api/v1/links/' . $l['code']),
            'stats' => array('href' => ls_base_url() . '/api/v1/links/' . $l['code'] . '/stats'),
        ),
    );
}

/** آمار یک لینک: جمع کلیک، سری ۳۰ روز اخیر (روزهای بدون کلیک صفر)، ارجاع‌دهنده‌های برتر */
function ls_stats($l)
{
    $series = array();
    for ($i = 29; $i >= 0; $i--) {
        $day = gmdate('Y-m-d', time() - $i * 86400);
        $series[] = array('date' => $day, 'clicks' => isset($l['daily'][$day]) ? $l['daily'][$day] : 0);
    }
    $refs = array();
    foreach ($l['referrers'] as $host => $n) { $refs[] = array('host' => (string)$host, 'clicks' => $n); }
    usort($refs, function ($a, $b) { return $b['clicks'] - $a['clicks']; });
    return array('code' => $l['code'], 'total_clicks' => $l['clicks'], 'last_click_at' => $l['last_click_at'],
                 'daily' => $series, 'referrers' => array_slice($refs, 0, 10));
}
