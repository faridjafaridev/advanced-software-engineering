# راهنمای استقرار و نگهداری

## ۱. پیش‌نیازها
- هاست cPanel با PHP نسخه‌ی **7.2 یا بالاتر** (در cPanel ← MultiPHP Manager).
- `mod_rewrite` فعال (در تقریباً همه‌ی هاست‌های cPanel فعال است).
- مجوز نوشتن در پوشه‌ی `data` (معمولاً پیش‌فرض است).
- گواهی SSL (در cPanel ← SSL/TLS Status ← Run AutoSSL).

## ۲. نصب
1. در cPanel یک ساب‌دامین بسازید (مثلاً `link.sae22.ir`) و **Document Root** آن را ببینید.
2. زیپ را در همان پوشه آپلود و Extract کنید. بعد از Extract باید داخل Document Root این‌ها را ببینید: `index.html`، `api/`، `assets/`، `docs/`، `data/`، `redirect.php`، `.htaccess` — **نه** یک پوشه‌ی اضافه‌ی دیگر.
3. «Show Hidden Files» را فعال کنید و مطمئن شوید `.htaccess` ریشه، `api/v1/.htaccess`، `api/lib/.htaccess` و `data/.htaccess` هستند.
4. نشانی سایت را باز کنید؛ سپس `/api/tests.php` (تست واحد) و `/docs/tests.html` (تست قرارداد) را اجرا کنید.

## ۳. ساختار پوشه‌ها

```
/ (Document Root)
├─ index.html  stats.html  developers.html  redirect.php  .htaccess
├─ assets/      استایل و جاوااسکریپت (sdk, common, صفحه‌ها)
├─ api/
│  ├─ lib/      هسته‌ی PHP (از بیرون بسته)
│  ├─ v1/       نقطه‌ی ورود API + openapi.json
│  └─ tests.php تست واحد
├─ docs/        مستندات
├─ tests/       تست‌های قرارداد (contract.js, run-node.js)
├─ data/        keys.json  links.json  rate/ (از بیرون بسته)
└─ tools/       ابزارهای ساخت مستندات و OpenAPI
```

## ۴. عیب‌یابی

| نشانه | علت محتمل | راه‌حل |
|---|---|---|
| ۴۰۴ برای صفحه‌ی اصلی | فایل‌ها داخل پوشه‌ی اضافه Extract شده‌اند | همه را به Document Root منتقل (Move) کنید |
| لینک `/s/abc` خطای 404 پیش‌فرض آپاچی می‌دهد | `.htaccess` ریشه نیست یا `AllowOverride` غیرفعال است | فایل پنهان را بررسی کنید؛ از پشتیبانی هاست بخواهید `AllowOverride All` را فعال کند |
| API خطای 404 می‌دهد (مثل `/api/v1/health`) | `api/v1/.htaccess` ناموجود | آن را آپلود کنید |
| همه‌ی درخواست‌های محافظت‌شده 401 `missing_api_key` | هاست هدر Authorization را حذف می‌کند | SDK خودکار هدر `X-API-Key` را هم می‌فرستد؛ در curl از `-H "X-API-Key: …"` استفاده کنید |
| خطای 500 `storage_unavailable` | پوشه‌ی `data` قابل نوشتن نیست | مجوز پوشه‌ی `data` را 755 و مالک را کاربر cPanel قرار دهید |
| صفحه‌ی سفید PHP | نسخه‌ی PHP قدیمی | نسخه را ≥ 7.2 انتخاب کنید |
| در مرورگر خطای CORS از سایت دیگر | پاسخ هدر CORS ندارد (معمولاً به‌دلیل خطای 500) | لاگ خطای cPanel را ببینید |

## ۵. پشتیبان‌گیری و نگهداری
- **پشتیبان:** تمام وضعیت سرویس در پوشه‌ی `data` است؛ کپی‌کردن همین پوشه کافی است.
- **پاک‌سازی:** فایل‌های `data/rate/*.json` موقتی‌اند و بدون خطر قابل‌حذف هستند.
- **به‌روزرسانی:** فایل‌های جدید را روی قبلی آپلود کنید؛ پوشه‌ی `data` را دست نزنید.
- **تغییر سقف‌ها:** فقط `api/lib/config.php`.
- **ساخت دوباره‌ی مستندات:** بعد از ویرایش فایل‌های `.md`، دستور `node tools/build_docs.js` (نیازمند `npm i marked`).

## ۶. چک‌لیست امنیتی قبل از ارائه
- [ ] `data/.htaccess` و `api/lib/.htaccess` موجودند (آدرس `/data/keys.json` باید 403 بدهد).
- [ ] سایت با HTTPS باز می‌شود.
- [ ] فایل `api/tests.php` را اگر لازم نیست حذف کنید.
