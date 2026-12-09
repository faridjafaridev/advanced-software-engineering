<?php
/**
 * index.php — «پوسته‌ی» برنامه‌ی React (App Shell)
 * ----------------------------------------------------------------
 * از نسخه‌ی ۴ این صفحه خودش محتوایی نمی‌سازد؛ فقط:
 *   ۱) یک <div id="root"> خالی می‌گذارد  (React داخل آن را می‌سازد)
 *   ۲) React و ReactDOM را از CDN بارگذاری می‌کند
 *   ۳) فایل ساخته‌شده‌ی برنامه (assets/react/app.js) را اجرا می‌کند
 * منطق و ظاهر واقعی در پوشه‌ی src (فایل‌های .jsx) نوشته شده است.
 */
declare(strict_types=1);

/** افزودن شماره‌ی نسخه (زمان تغییر فایل) به آدرس، تا بعد از هر به‌روزرسانی مرورگر فایل قدیمی را کش نکند */
function asset(string $path): string
{
    $file = __DIR__ . '/' . $path;
    return $path . '?v=' . (is_file($file) ? filemtime($file) : '0');
}
?>
<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="سرویس ابزارهای فارسی: کد ملی، تبدیل تاریخ، عدد به حروف، کارت و شبا">
  <title>سرویس ابزارهای فارسی</title>
  <link rel="stylesheet" href="<?= asset('assets/style.css') ?>">
</head>
<body>
  <!-- React تمام محتوا را اینجا می‌سازد؛ تا آن موقع (یا اگر جاوااسکریپت خاموش بود) این پیام دیده می‌شود -->
  <div id="root">
    <div class="container" style="padding:40px 16px;text-align:center">
      <p>⏳ در حال بارگذاری برنامه…</p>
      <noscript>برای استفاده از این برنامه باید جاوااسکریپت فعال باشد.</noscript>
    </div>
  </div>
  <div id="toast"></div>

  <!-- ۱) کتابخانه‌ی React و ReactDOM (نسخه‌ی ثابت از cdnjs) -->
  <script src="https://cdnjs.cloudflare.com/ajax/libs/react/18.3.1/umd/react.production.min.js" crossorigin></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/react-dom/18.3.1/umd/react-dom.production.min.js" crossorigin></script>
  <!-- ۲) ابزارهای مشترک: کلاس ApiClient، تم تاریک/روشن، toast، کپی (بازاستفاده از نسخه‌ی ۳) -->
  <script src="<?= asset('assets/app.js') ?>"></script>
  <!-- ۳) خود برنامه — فقط اگر React بارگذاری شده باشد اجرا می‌شود -->
  <script>
    if (window.React && window.ReactDOM) {
      var s = document.createElement('script');
      s.src = "<?= asset('assets/react/app.js') ?>";
      document.body.appendChild(s);
    } else {
      document.getElementById('root').innerHTML =
        '<div class="container" style="padding:40px 16px;text-align:center">' +
        '⚠️ بارگذاری React ناموفق بود. اتصال اینترنت را بررسی کنید و صفحه را دوباره باز کنید.</div>';
    }
  </script>
</body>
</html>
