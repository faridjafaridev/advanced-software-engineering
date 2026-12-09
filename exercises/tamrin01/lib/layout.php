<?php
/**
 * lib/layout.php — قالب مشترک صفحات (سربرگ، منو، پاورقی)
 * همه‌ی صفحات (index / stats / tests) از همین توابع استفاده می‌کنند؛ یعنی ظاهر فقط یک‌جا نوشته شده (Reusability).
 */
declare(strict_types=1);

/** escape امن برای نمایش در HTML */
if (!function_exists('h')) {
    function h($s): string { return htmlspecialchars((string)$s, ENT_QUOTES, 'UTF-8'); }
}

/** شروع صفحه: <head>، منوی بالا. اگر $hero داده شود، بخش بالای رنگی هم ساخته می‌شود */
function page_head(string $title, string $active = '', string $heroHtml = ''): void
{
    $nav = [
        'services'     => ['index.php#/services', 'سرویس‌ها'],
        'architecture' => ['index.php#/architecture', 'معماری'],
        'changelog'    => ['index.php#/changelog', 'تغییرات'],
        'openapi'      => ['api.php?action=openapi', 'OpenAPI'],
        'stats'        => ['stats.php', 'مانیتورینگ'],
        'tests'        => ['tests.php', 'تست'],
    ];
    header('Content-Type: text/html; charset=utf-8');
    echo '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">';
    echo '<meta name="viewport" content="width=device-width, initial-scale=1">';
    echo '<title>' . h($title) . '</title><link rel="stylesheet" href="assets/style.css"></head><body>';
    echo '<nav class="nav"><div class="container"><a class="brand" href="index.php">⚙️ سرویس ابزارهای فارسی</a>';
    foreach ($nav as $key => [$href, $label]) {
        echo '<a class="link' . ($key === $active ? ' active' : '') . '" href="' . h($href) . '">' . h($label) . '</a>';
    }
    echo '<button class="icon-btn" onclick="toggleTheme()" title="تم روشن/تاریک">🌗</button></div></nav>';
    echo $heroHtml;
}

/** پایان صفحه: پاورقی و اسکریپت مشترک */
function page_foot(): void
{
    $ver = function_exists('config') ? (string)config('app_version') : '';
    echo '<footer><div class="container">نسخه ' . h($ver) . ' — تمرین درس مهندسی نرم‌افزار پیشرفته<br>';
    echo 'سید علی ابراهیمی • <a href="https://sae22.ir" target="_blank" rel="noopener">sae22.ir</a></div></footer>';
    echo '<div id="toast"></div><script src="assets/app.js"></script>';
}
