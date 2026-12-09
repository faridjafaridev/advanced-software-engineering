نام و نام خانوادگی: سید علی ابراهیمی

شماره‌ی دانشجویی: 405119263



سرویس ابزارهای فارسی — نسخه ۴ (PHP API + رابط React)

======================================================

راه‌اندازی روی cPanel

&#x20; 1) ساب‌دامین uni.sae22.ir را بساز، زیپ را در Document Root آپلود و Extract کن.

&#x20; 2) https://uni.sae22.ir را باز کن. (PHP 7.4 یا بالاتر؛ پوشه‌ی data باید قابل نوشتن باشد.)

&#x20; 3) /tests.php را باز کن: همه‌ی ردیف‌ها باید سبز باشند.

&#x20; نیازی به Node یا Composer روی هاست نیست؛ فایل React از قبل build شده است.

&#x20; (مرورگر کاربر React را از cdnjs می‌گیرد؛ پس هنگام نمایش به اینترنت نیاز دارد.)



ساختار

&#x20; index.php             پوسته‌ی React (یک div خالی + بارگذاری اسکریپت‌ها)

&#x20; src/                  کد منبع React (فایل‌های .jsx) — این‌ها را توضیح بده

&#x20;   main.jsx            شروع برنامه

&#x20;   App.jsx             کامپوننت ریشه و state های سراسری

&#x20;   hooks.js            Hook های سفارشی: useAsync، useLocalStorage، useHashTab

&#x20;   api.js              ارتباط با سرور (ApiClient + normalize)

&#x20;   constants.js        برچسب‌های فارسی

&#x20;   components/         Navbar، Hero، SettingsBar، ServicesTab، ServiceCard،

&#x20;                       ResultView، History، Architecture، Changelog

&#x20; assets/react/app.js   خروجی build شده‌ی src (همین فایل اجرا می‌شود)

&#x20; assets/app.js         ApiClient + تم + toast (مشترک)      assets/style.css  استایل مشترک

&#x20; api.php               دروازه‌ی API      lib/registry.php  رجیستری سرویس‌ها

&#x20; lib/services.php      منطق سرویس‌ها    lib/middleware.php کلید، نرخ، لاگ

&#x20; lib/changelog.php     تاریخچه‌ی تغییرات    stats.php  مانیتورینگ    tests.php  تست

&#x20; EXPLAIN.txt           راهنمای توضیح دادن پروژه به استاد



تغییر در کد React (اختیاری، روی کامپیوتر خودت)

&#x20; npm install        (یک بار)

&#x20; npm run build      ← assets/react/app.js دوباره ساخته می‌شود؛ آن را آپلود کن.



سرویس‌ها: national-code ، date ، words ، card ، iban ، invoice (ترکیبی)   |   سیستمی: registry ، openapi ، health ، changelog

نمونه‌ها

&#x20; /api.php?action=words\&n=1250000          /api.php?v=1\&action=words\&n=1250000

&#x20; /v2/national-code?code=0013542419        /stats.php?key=admin-key-456

قبل از ارائه: کلیدهای config.php را عوض کن.



