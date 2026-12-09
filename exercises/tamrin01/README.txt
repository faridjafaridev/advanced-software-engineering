سرویس ابزارهای فارسی — نسخه ۴ (PHP API + رابط React)
======================================================
راه‌اندازی روی cPanel
  1) ساب‌دامین uni.sae22.ir را بساز، زیپ را در Document Root آپلود و Extract کن.
  2) https://uni.sae22.ir را باز کن. (PHP 7.4 یا بالاتر؛ پوشه‌ی data باید قابل نوشتن باشد.)
  3) /tests.php را باز کن: همه‌ی ردیف‌ها باید سبز باشند.
  نیازی به Node یا Composer روی هاست نیست؛ فایل React از قبل build شده است.
  (مرورگر کاربر React را از cdnjs می‌گیرد؛ پس هنگام نمایش به اینترنت نیاز دارد.)

ساختار
  index.php             پوسته‌ی React (یک div خالی + بارگذاری اسکریپت‌ها)
  src/                  کد منبع React (فایل‌های .jsx) — این‌ها را توضیح بده
    main.jsx            شروع برنامه
    App.jsx             کامپوننت ریشه و state های سراسری
    hooks.js            Hook های سفارشی: useAsync، useLocalStorage، useHashTab
    api.js              ارتباط با سرور (ApiClient + normalize)
    constants.js        برچسب‌های فارسی
    components/         Navbar، Hero، SettingsBar، ServicesTab، ServiceCard،
                        ResultView، History، Architecture، Changelog
  assets/react/app.js   خروجی build شده‌ی src (همین فایل اجرا می‌شود)
  assets/app.js         ApiClient + تم + toast (مشترک)      assets/style.css  استایل مشترک
  api.php               دروازه‌ی API      lib/registry.php  رجیستری سرویس‌ها
  lib/services.php      منطق سرویس‌ها    lib/middleware.php کلید، نرخ، لاگ
  lib/changelog.php     تاریخچه‌ی تغییرات    stats.php  مانیتورینگ    tests.php  تست
  EXPLAIN.txt           راهنمای توضیح دادن پروژه به استاد

تغییر در کد React (اختیاری، روی کامپیوتر خودت)
  npm install        (یک بار)
  npm run build      ← assets/react/app.js دوباره ساخته می‌شود؛ آن را آپلود کن.

سرویس‌ها: national-code ، date ، words ، card ، iban ، invoice (ترکیبی)   |   سیستمی: registry ، openapi ، health ، changelog
نمونه‌ها
  /api.php?action=words&n=1250000          /api.php?v=1&action=words&n=1250000
  /v2/national-code?code=0013542419        /stats.php?key=admin-key-456
قبل از ارائه: کلیدهای config.php را عوض کن.
