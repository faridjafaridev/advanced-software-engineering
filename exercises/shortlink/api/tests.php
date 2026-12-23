<?php
/**
 * api/tests.php — تست‌های واحد (Unit Test) منطق سرویس
 * باز کردن این صفحه روی هاست = اجرای همه‌ی تست‌ها. (تست‌های «قرارداد API» جدا و در docs/tests.html هستند.)
 * هر تست یک «ادعا» درباره‌ی رفتار یک تابع است؛ اگر ادعا غلط باشد ردیف قرمز می‌شود.
 */
require_once __DIR__ . '/lib/bootstrap.php';
header('Content-Type: text/html; charset=utf-8');

$results = array();
function check($title, $cond, $detail = '')
{
    global $results;
    $results[] = array($title, (bool)$cond, (string)$detail);
}

// ---------- اعتبارسنجی نشانی ----------
check('نشانی https معتبر پذیرفته می‌شود',            ls_validate_url('https://example.com/a?b=1#c') === null);
check('نشانی http معتبر پذیرفته می‌شود',             ls_validate_url('http://example.com') === null);
check('پروتکل javascript: رد می‌شود',               ls_validate_url('javascript:alert(1)') !== null);
check('پروتکل ftp رد می‌شود',                       ls_validate_url('ftp://example.com/file') !== null);
check('نشانی بدون میزبان رد می‌شود',                ls_validate_url('https://') !== null);
check('نشانی دارای فاصله رد می‌شود',                ls_validate_url('https://example.com/a b') !== null);
check('نشانی با نام‌کاربری و رمز رد می‌شود',         ls_validate_url('https://user:pass@example.com') !== null);
check('نشانی خالی رد می‌شود',                        ls_validate_url('') !== null);
check('نشانی بیش از ۲۰۴۸ نویسه رد می‌شود',          ls_validate_url('https://example.com/' . str_repeat('a', 2100)) !== null);
check('نشانی همین سرویس رد می‌شود (ضد حلقه)',        ls_validate_url('https://link.example.ir/s/abc', 'link.example.ir') !== null);

// ---------- alias ----------
check('alias معتبر',                                 ls_validate_alias('my-page_1') === null);
check('alias کوتاه‌تر از ۳ نویسه رد می‌شود',        ls_validate_alias('ab') !== null);
check('alias دارای نویسه‌ی غیرمجاز رد می‌شود',       ls_validate_alias('a b!') !== null);
check('alias رزروشده رد می‌شود',                     ls_validate_alias('api') !== null && ls_validate_alias('Docs') !== null);

// ---------- کد تصادفی ----------
$c = ls_random_code(LS_CODE_LENGTH);
check('طول کد تصادفی درست است',                      strlen($c) === LS_CODE_LENGTH, $c);
check('کد تصادفی فقط حروف/ارقام مجاز دارد',          preg_match('/^[a-zA-Z2-9]+$/', $c) === 1, $c);
check('دو کد تصادفی با هم فرق دارند',                ls_random_code(12) !== ls_random_code(12));

// ---------- انقضا ----------
check('لینک بدون انقضا منقضی نیست',                  ls_expired(array('expires_at' => null)) === false);
check('لینک گذشته منقضی است',                        ls_expired(array('expires_at' => '2000-01-01T00:00:00Z')) === true);
check('لینک آینده منقضی نیست',                       ls_expired(array('expires_at' => '2999-01-01T00:00:00Z')) === false);

// ---------- آمار ----------
$today = gmdate('Y-m-d');
$link = array('code' => 'x1', 'clicks' => 5, 'last_click_at' => null, 'daily' => array($today => 3), 'referrers' => array('a.com' => 1, 'direct' => 4));
$st = ls_stats($link);
check('سری آمار ۳۰ روز دارد',                        count($st['daily']) === 30);
check('امروز در آخر سری و با شمارش درست است',        $st['daily'][29]['date'] === $today && $st['daily'][29]['clicks'] === 3);
check('ارجاع‌دهنده‌ها به ترتیب تعداد مرتب‌اند',      $st['referrers'][0]['host'] === 'direct');

// ---------- کلید و هش ----------
check('هش SHA-256 کلید ۶۴ نویسه‌ی هگز است',          strlen(hash('sha256', 'sk_test')) === 64);

// ---------- محدودیت نرخ (روی یک سطل آزمایشی) ----------
$bucket = 'test-' . ls_short_hash(uniqid('', true));
$r1 = ls_rate_hit($bucket, 2, 60); $r2 = ls_rate_hit($bucket, 2, 60); $r3 = ls_rate_hit($bucket, 2, 60);
check('دو درخواست اول مجازند و سومی رد می‌شود',      $r1['allowed'] && $r2['allowed'] && !$r3['allowed']);
check('تعداد باقی‌مانده درست کم می‌شود',             $r1['remaining'] === 1 && $r2['remaining'] === 0);
@unlink(LS_DATA_DIR . '/rate/' . $bucket . '.json');

// ---------- ذخیره‌سازی ----------
$tmp = sys_get_temp_dir() . '/ls_test_' . uniqid() . '.json';
$store = new JsonStore($tmp, array('n' => 0));
$store->update(function (&$d) { $d['n'] += 5; });
check('JsonStore: نوشتن و خواندن',                   $store->read()['n'] === 5);
try { $store->update(function (&$d) { $d['n'] = 99; throw new Exception('x'); }); } catch (Exception $e) { }
check('JsonStore: خطا در تابع، داده را تغییر نمی‌دهد', $store->read()['n'] === 5);
@unlink($tmp);

$pass = count(array_filter($results, function ($r) { return $r[1]; }));
?>
<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>تست‌های واحد</title>
<style>body{font-family:Tahoma,sans-serif;max-width:760px;margin:24px auto;padding:0 14px}
.r{padding:6px 10px;margin:4px 0;border-radius:4px;border:1px solid #ddd}.ok{background:#f1f8f1}.bad{background:#fdf0f0;border-color:#d99}code{font-size:12px;direction:ltr;display:block;color:#555}</style></head><body>
<h2>تست‌های واحد: <?= $pass ?> از <?= count($results) ?> قبول شد</h2>
<?php foreach ($results as $r): ?>
  <div class="r <?= $r[1] ? 'ok' : 'bad' ?>"><?= $r[1] ? '✔' : '✘' ?> <?= htmlspecialchars($r[0], ENT_QUOTES, 'UTF-8') ?>
  <?php if (!$r[1] && $r[2] !== ''): ?><code><?= htmlspecialchars($r[2], ENT_QUOTES, 'UTF-8') ?></code><?php endif; ?></div>
<?php endforeach; ?>
<p><a href="../docs/tests.html">اجرای تست‌های قرارداد API (در مرورگر)</a></p>
</body></html>
