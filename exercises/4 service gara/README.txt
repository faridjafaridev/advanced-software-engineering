فروشگاه تک‌صفحه‌ای سرویس‌گرا — تمرین مهندسی نرم‌افزار پیشرفته
================================================================
دانشجو: سید علی ابراهیمی    استاد: مجید ابوطالبی    دانشگاه آزاد اسلامی واحد ساری

راه‌اندازی روی cPanel (۴ مرحله)
  ۱) در cPanel ← Domains یک ساب‌دامین بساز (مثلاً shop.sae22.ir) و ستون «Document Root» آن را یادداشت کن.
  ۲) زیپ را در همان پوشه آپلود و Extract کن. بعد از Extract باید داخل Document Root این‌ها را ببینی:
         index.html   api/   assets/   data/   docs/   .htaccess      (نه یک پوشه‌ی اضافه‌ی دیگر)
  ۳) https://shop.sae22.ir را باز کن. (PHP نسخه 7.2 یا بالاتر؛ افزونه‌های curl و dom که معمولاً فعال‌اند.)
  ۴) صفحه‌ی https://shop.sae22.ir/api/tests.php را باز کن؛ همه‌ی ردیف‌ها باید سبز باشند.

اگر خطای 404 دیدی
  • فایل‌ها داخل یک پوشه‌ی اضافه رفته‌اند (مثلاً uni-exercises/…)؛ همه را به Document Root منتقل (Move) کن.
  • در همان پوشه فایل قدیمی index.php/index.html وجود دارد؛ آن را عوض یا حذف کن.
  • ساب‌دامین تازه ساخته شده؛ چند دقیقه صبر کن و Ctrl+F5 بزن.
  • فقط آدرس‌های /api/... خطا می‌دهند؟ مطمئن شو فایل‌های .htaccess داخل api/catalog ، api/shipping ، api/orders هستند (در File Manager گزینه‌ی Show Hidden Files).
اگر در api/tests.php بخش «HTTP» قرمز بود
  • سرویس‌ها با درخواست HTTP به دامنه‌ی خودشان همدیگر را صدا می‌زنند. اگر خطای SSL بود، SHOP_VERIFY_TLS را در api/shared/config.php روی false بگذار.
  • مجوز نوشتن پوشه‌ی data را بررسی کن (۷۵۵ و مالک = کاربر cPanel).

ساختار
  index.html                  صفحه‌ی تک‌صفحه‌ای (SPA)
  assets/css/app.css          طراحی (متغیرهای طراحی، تم روشن/تاریک، ریسپانسیو)
  assets/js/app.js            شروع برنامه + مسیریابی
  assets/js/core/             کدهای عمومی و قابل‌استفاده‌ی مجدد: dom.js ، http.js ، soap.js ، wsdl.js ، store.js ، format.js
  assets/js/ui/               اجزای UI قابل‌استفاده‌ی مجدد: components.js ، TraceList.js
  assets/js/services/         api.js (مشتری سرویس‌ها) ، state.js (سبد و ردیابی)
  assets/js/views/            صفحه‌ها: shop ، cart ، orders ، services ، wsdl ، about
  api/index.php               رجیستری سرویس‌ها (کشف سرویس)
  api/shared/                 کد مشترک PHP: http.php (Router) ، client.php ، soap.php ، storage.php ، util.php ، registry.php
  api/catalog/                سرویس ۱ — REST
  api/shipping/               سرویس ۲ — REST
  api/pricing/                سرویس ۳ — SOAP + pricing.wsdl
  api/orders/                 سرویس ۴ — REST و هماهنگ‌کننده
  api/tests.php               تست خودکار       data/  ذخیره‌ی داده‌ها (از بیرون بسته است)
  docs/EXPLAIN.txt            راهنمای توضیح دادن پروژه به استاد
