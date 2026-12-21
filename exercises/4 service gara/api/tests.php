<?php
/**
 * api/tests.php — تست خودکار (باز کردن این صفحه روی هاست = اجرای همه‌ی تست‌ها)
 *  بخش ۱: تست «واحد» منطق سرویس‌ها و ابزارهای مشترک
 *  بخش ۲: تست «یکپارچه»: صدا زدن واقعی سرویس‌ها از طریق HTTP (همان مسیری که سرویس سفارش می‌رود)
 * بعد از ارائه‌ی نهایی می‌توانی این فایل را حذف کنی.
 */
require_once __DIR__ . '/shared/bootstrap.php';
require_once __DIR__ . '/pricing/logic.php';
require_once __DIR__ . '/shipping/logic.php';

header('Content-Type: text/html; charset=utf-8');
$results = array();
function check($title, $cond, $detail = '')
{
    global $results;
    $results[] = array($title, (bool)$cond, (string)$detail);
}
function throws_status($fn)
{
    try { $fn(); } catch (ApiError $e) { return $e->status; }
    return 0;
}

// ---------- بخش ۱: واحد ----------
$t = pricing_calculate_totals(5000000, 'sae10');
check('قیمت‌گذاری: تخفیف ۱۰٪', $t['discount'] === 500000 && $t['couponApplied'] === true, json_encode($t));
check('قیمت‌گذاری: مالیات روی مبلغ بعد از تخفیف', $t['taxable'] === 4500000 && $t['tax'] === 450000 && $t['total'] === 4950000);
$t = pricing_calculate_totals(1000000, '');
check('قیمت‌گذاری: بدون کد', $t['discount'] === 0 && $t['total'] === 1100000);
check('قیمت‌گذاری: VIP20 زیر حداقل رد می‌شود', pricing_validate_coupon('VIP20', 1000000)['valid'] === false);
check('قیمت‌گذاری: کد ناموجود', pricing_validate_coupon('XYZ', 1000000)['valid'] === false);

$q = shipping_quote('ساری', 2.5);
check('ارسال: ساری ۲٫۵ کیلو (۳ کیلوی قابل‌محاسبه)', $q['cost'] === 400000 + 2 * 60000 && $q['billable_kg'] === 3, json_encode($q));
check('ارسال: شهر ناشناخته ← 422', throws_status(function () { shipping_quote('پاریس', 1); }) === 422);
check('ارسال: وزن بیش از حد ← 422', throws_status(function () { shipping_quote('ساری', 99); }) === 422);

$xml = soap_envelope_xml('urn:sae:pricing', 'CalculateTotals', array('subtotal' => 1000, 'couponCode' => 'A&B', 'flag' => true));
$p = soap_parse($xml);
check('SOAP: ساخت و خواندن پاکت (رفت و برگشت)', $p['name'] === 'CalculateTotals' && $p['fields']['subtotal'] === '1000' && $p['fields']['couponCode'] === 'A&B' && $p['fields']['flag'] === 'true', json_encode($p));
$f = soap_parse(soap_fault_xml('soap:Client', 'خطا <تست>'));
check('SOAP: Fault', $f['name'] === 'Fault' && $f['fields']['faultstring'] === 'خطا <تست>', json_encode($f));
try { soap_parse('not xml'); $bad = false; } catch (SoapFaultException $e) { $bad = true; }
check('SOAP: XML نامعتبر ← Fault', $bad);

$tmp = sys_get_temp_dir() . '/shop_test_' . uniqid() . '.json';
$st = new JsonStore($tmp, array('n' => 0));
$st->update(function (&$d) { $d['n'] = $d['n'] + 5; });
check('ذخیره‌سازی JSON با قفل', $st->read()['n'] === 5);
@unlink($tmp);

check('ارقام فارسی نرمال می‌شوند', normalize_digits('۰۹۱۲') === '0912');

// ---------- بخش ۲: یکپارچه (HTTP واقعی) ----------
$c = new ServiceClient();
try {
    $r = $c->json('catalog', 'GET /products', 'GET', service_url('catalog', '/products'));
    check('HTTP: کاتالوگ فهرست کالا می‌دهد', $r['count'] >= 10, 'count=' . $r['count']);
    $r = $c->json('catalog', 'GET /products?q=کتاب', 'GET', service_url('catalog', '/products?q=' . rawurlencode('کتاب')));
    check('HTTP: جستجوی کاتالوگ', $r['count'] === 3, 'count=' . $r['count']);
    $r = $c->json('shipping', 'GET /quote', 'GET', service_url('shipping', '/quote?city=' . rawurlencode('ساری') . '&weight=1'));
    check('HTTP: سرویس ارسال', $r['cost'] === 400000, json_encode($r));
    $r = $c->soap('pricing', service_url('pricing', '/'), 'urn:sae:pricing', 'CalculateTotals', array('subtotal' => 1000000, 'couponCode' => 'WELCOME'));
    check('HTTP: سرویس SOAP قیمت‌گذاری', $r['discount'] === '50000' && $r['total'] === '1045000', json_encode($r));
    list($status, $wsdl, $ms) = $c->request('GET', service_url('pricing', '/') . '?wsdl');
    check('HTTP: WSDL ارائه می‌شود و آدرس سرویس در آن است', $status === 200 && strpos($wsdl, 'PricingService') !== false && strpos($wsdl, '__ENDPOINT__') === false);
    $r = $c->json('orders', 'POST /quotes', 'POST', service_url('orders', '/quotes'),
                  array('items' => array(array('productId' => 1, 'quantity' => 1)), 'city' => 'ساری', 'coupon' => ''));
    check('HTTP: سرویس سفارش سه سرویس دیگر را صدا می‌زند (پیش‌فاکتور)', isset($r['grandTotal']) && count($r['trace']) === 3, json_encode($r));
} catch (ApiError $e) {
    check('HTTP: فراخوانی سرویس‌ها', false, $e->getMessage() . ' — اگر هاست درخواست به دامنه‌ی خودش را مسدود کرده باشد این تست‌ها رد می‌شوند');
}

$pass = count(array_filter($results, function ($r) { return $r[1]; }));
?>
<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>تست‌ها</title>
<style>body{font-family:Tahoma,sans-serif;max-width:820px;margin:20px auto;padding:0 14px}
.r{padding:8px 12px;margin:5px 0;border-radius:8px}.ok{background:#dcfce7}.bad{background:#fee2e2}code{font-size:12px;direction:ltr;display:block;color:#555}</style></head><body>
<h2><?= $pass === count($results) ? '✅' : '⚠️' ?> <?= $pass ?> از <?= count($results) ?> تست قبول شد</h2>
<?php foreach ($results as $r): ?>
  <div class="r <?= $r[1] ? 'ok' : 'bad' ?>"><?= $r[1] ? '✅' : '❌' ?> <?= htmlspecialchars($r[0], ENT_QUOTES, 'UTF-8') ?>
  <?php if (!$r[1] && $r[2] !== ''): ?><code><?= htmlspecialchars($r[2], ENT_QUOTES, 'UTF-8') ?></code><?php endif; ?></div>
<?php endforeach; ?>
</body></html>
