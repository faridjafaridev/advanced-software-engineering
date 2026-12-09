<?php
/**
 * tests.php — تست خودکار (Unit Test ساده): با باز کردن این صفحه همه‌ی سرویس‌ها آزموده می‌شوند.
 * ردیف سبز = قبول، قرمز = رد. (بعد از ارائه‌ی نهایی می‌توانی این فایل را حذف کنی.)
 */
declare(strict_types=1);
require_once __DIR__ . '/lib/services.php';
require_once __DIR__ . '/lib/registry.php';
require_once __DIR__ . '/lib/layout.php';

$results = [];
/** مقایسه‌ی خروجی واقعی با مورد انتظار */
function check(string $title, $actual, $expected): void
{
    global $results;
    $results[] = [$title, $actual === $expected, var_export($actual, true), var_export($expected, true)];
}
$reg = service_registry();

// --- کد ملی ---
check('کد ملی معتبر',       validate_national_code('0013542419')['valid'], true);
check('کد ملی نامعتبر',     validate_national_code('1234567890')['valid'], false);
check('کد ملی ارقام یکسان', validate_national_code('1111111111')['valid'], false);

// --- تاریخ ---
check('میلادی→شمسی ۲۰۲۶-۱۱-۲۵', gregorian_to_jalali(2026, 11, 25), [1405, 9, 4]);
check('شمسی→میلادی ۱۴۰۵-۰۹-۰۴', jalali_to_gregorian(1405, 9, 4), [2026, 11, 25]);
check('نوروز ۱۴۰۳',              gregorian_to_jalali(2024, 3, 20), [1403, 1, 1]);
check('سال کبیسه ۱۳۹۹/۱۲/۳۰',    jalali_to_gregorian(1399, 12, 30), [2021, 3, 20]);

// --- عدد به حروف ---
check('صفر',       number_to_words(0), 'صفر');
check('۱۰۵',       number_to_words(105), 'صد و پنج');
check('۲۰۲۶',      number_to_words(2026), 'دو هزار و بیست و شش');
check('۱٬۲۵۰٬۰۰۰', number_to_words(1250000), 'یک میلیون و دویست و پنجاه هزار');
check('منفی ۴۵',   number_to_words(-45), 'منفی چهل و پنج');

// --- کارت و شبا ---
check('کارت معتبر',   validate_card_number('6037991899971232')['valid'], true);
check('کارت نامعتبر', validate_card_number('6037991899971234')['valid'], false);
check('شبا معتبر',    validate_iban('IR050170000000123456789012')['valid'], true);
check('شبا نامعتبر',  validate_iban('IR060170000000123456789012')['valid'], false);

// --- ارقام فارسی ---
check('نرمال‌سازی ارقام', normalize_digits('۰۰۱۳۵۴۲۴۱۹'), '0013542419');

// --- از طریق رجیستری ---
check('رجیستری: words', $reg['words']['handler'](['n' => '2026'])['words'], 'دو هزار و بیست و شش');
check('رجیستری: date',  $reg['date']['handler'](['date' => '2026-11-25', 'to' => 'jalali'])['result'], '1405-09-04');
try { $reg['words']['handler'](['n' => 'abc']); $threw = false; } catch (InvalidArgumentException $e) { $threw = true; }
check('ورودی نامعتبر خطا می‌دهد', $threw, true);

// --- سرویس ترکیبی (Reusability) ---
$inv = call_service('invoice', ['amount' => '1250000', 'date' => '1405-09-04']);
check('invoice: مبلغ به حروف', $inv['amount_words'], 'یک میلیون و دویست و پنجاه هزار ریال');
check('invoice: تاریخ میلادی', $inv['gregorian_date'], '2026-11-25');
check('invoice: بدون کارت',    isset($inv['card']), false);
$inv2 = call_service('invoice', ['amount' => '1000', 'date' => '1405-09-04', 'card' => '6037991899971232']);
check('invoice: با کارت معتبر', $inv2['card']['valid'], true);
try { call_service('no-such-service', []); $threw = false; } catch (InvalidArgumentException $e) { $threw = true; }
check('call_service: سرویس ناموجود خطا می‌دهد', $threw, true);

$pass = count(array_filter($results, function ($r) { return $r[1]; }));
page_head('تست خودکار', 'tests');
?>
<main class="container section">
  <h2><?= $pass === count($results) ? '✅' : '⚠️' ?> نتیجه‌ی تست: <?= $pass ?> از <?= count($results) ?> قبول</h2>
  <?php foreach ($results as $r): ?>
    <div class="t <?= $r[1] ? 'ok' : 'bad' ?>"><?= $r[1] ? '✅' : '❌' ?> <?= h($r[0]) ?>
      <?php if (!$r[1]): ?><br><code>actual: <?= h($r[2]) ?> | expected: <?= h($r[3]) ?></code><?php endif; ?></div>
  <?php endforeach; ?>
</main>
<?php page_foot(); ?>
</body></html>
