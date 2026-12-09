<?php
/**
 * stats.php — داشبورد مانیتورینگ (فقط برای کلید با نقش admin)
 * آدرس:  stats.php?key=admin-key-456      (خروجی JSON: &format=json)
 */
declare(strict_types=1);
require_once __DIR__ . '/lib/middleware.php';
require_once __DIR__ . '/lib/layout.php';

// ---- فقط مدیر ----
$key  = request_header('X-API-Key') ?? ($_GET['key'] ?? '');
$keys = config('api_keys');
if (!is_string($key) || !isset($keys[$key]) || $keys[$key]['role'] !== 'admin') {
    http_response_code(403);
    page_head('مانیتورینگ', 'stats');
    echo '<main class="container section"><div class="card"><h3>🔒 دسترسی فقط برای مدیر</h3>'
       . '<p class="muted">برای دیدن آمار، کلید مدیر را در آدرس بده: <code>stats.php?key=...</code></p></div></main>';
    page_foot(); echo '</body></html>';
    exit;
}

// ---- خواندن آخرین ۵۰۰۰ خط لاگ ----
$file = data_dir() . '/requests.log';
$rows = [];
if (is_file($file)) {
    $lines = file($file, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [];
    foreach (array_slice($lines, -5000) as $l) {
        $r = json_decode($l, true);
        if (is_array($r)) { $rows[] = $r; }
    }
}

// ---- محاسبه‌ی آمار ----
$bySvc = []; $byStatus = []; $sumMs = 0.0;
foreach ($rows as $r) {
    $s  = (string)($r['service'] ?? '?');
    $st = (string)($r['status'] ?? 0);
    $bySvc[$s]     = ($bySvc[$s] ?? 0) + 1;
    $byStatus[$st] = ($byStatus[$st] ?? 0) + 1;
    $sumMs        += (float)($r['ms'] ?? 0);
}
arsort($bySvc);
ksort($byStatus);
$total = count($rows);
$avg   = $total ? round($sumMs / $total, 2) : 0;
$ok    = 0;
foreach ($byStatus as $code => $n) { if ((int)$code < 400) { $ok += $n; } }
$last  = array_reverse(array_slice($rows, -20));

if (($_GET['format'] ?? '') === 'json') {
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode(['total' => $total, 'avg_ms' => $avg, 'by_service' => $bySvc,
                      'by_status' => $byStatus, 'last' => $last], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
    exit;
}

/** رسم یک نمودار میله‌ای ساده با CSS */
function bars(array $data): void
{
    $max = $data ? max($data) : 1;
    foreach ($data as $k => $v) {
        echo '<div class="bar"><span style="min-width:110px">' . h($k) . '</span><div class="track"><div class="fill" style="width:'
           . round($v / $max * 100) . '%"></div></div><b>' . h($v) . '</b></div>';
    }
    if (!$data) { echo '<p class="muted">هنوز داده‌ای ثبت نشده.</p>'; }
}

page_head('مانیتورینگ سرویس', 'stats');
?>
<main class="container section">
  <h2>📊 مانیتورینگ سرویس</h2>
  <div class="stats">
    <div class="card stat"><div class="num"><?= h($total) ?></div>کل درخواست‌ها</div>
    <div class="card stat"><div class="num"><?= h($total ? round($ok / $total * 100) : 0) ?>٪</div>درخواست موفق</div>
    <div class="card stat"><div class="num"><?= h($avg) ?></div>میانگین زمان (ms)</div>
  </div>
  <div class="grid" style="margin-top:14px">
    <div class="card"><h3>به تفکیک سرویس</h3><?php bars($bySvc); ?></div>
    <div class="card"><h3>به تفکیک کد HTTP</h3><?php bars($byStatus); ?></div>
  </div>
  <div class="card scroll" style="margin-top:14px"><h3>۲۰ درخواست آخر</h3>
    <table><tr><th>زمان (UTC)</th><th>سرویس</th><th>نسخه</th><th>مشتری</th><th>وضعیت</th><th>ms</th></tr>
    <?php foreach ($last as $r): ?>
      <tr><td><?= h($r['time'] ?? '') ?></td><td><?= h($r['service'] ?? '') ?></td><td><?= h($r['version'] ?? '') ?></td>
          <td><?= h($r['client'] ?? '') ?></td><td><?= h($r['status'] ?? '') ?></td><td><?= h($r['ms'] ?? '') ?></td></tr>
    <?php endforeach; ?></table>
  </div>
</main>
<?php page_foot(); ?>
</body></html>
