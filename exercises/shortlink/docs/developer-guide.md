# راهنمای توسعه‌دهنده

این راهنما نشان می‌دهد چطور در **۵ دقیقه** از API سرویس ShortLink در برنامه‌ی خودتان استفاده کنید. جزئیات هر مسیر در [مرجع API](api.html) است.

## ۱. شروع سریع

**گام ۱ — دریافت کلید.** از [صفحه‌ی توسعه‌دهندگان](../developers.html) یا با curl:

```bash
curl -X POST {BASE}/api/v1/keys \
  -H "Content-Type: application/json" \
  -d '{"name": "برنامه‌ی من"}'
```

پاسخ (کد 201) شامل `api_key` است. **کلید فقط همین یک‌بار نمایش داده می‌شود**؛ آن را نگه دارید.

**گام ۲ — ساخت لینک.**

```bash
curl -X POST {BASE}/api/v1/links \
  -H "Authorization: Bearer sk_شما" \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/a/very/long/page"}'
```

**گام ۳ — خواندن آمار.**

```bash
curl {BASE}/api/v1/links/k7Fa9x/stats -H "Authorization: Bearer sk_شما"
```

## ۲. اصول کلی

| مورد | مقدار |
|---|---|
| نشانی پایه | `{BASE}/api/v1` |
| قالب داده | JSON با UTF-8 |
| احراز هویت | `Authorization: Bearer <key>` **یا** `X-API-Key: <key>` |
| زمان‌ها | ISO 8601 در UTC، مثل `2026-12-21T10:30:00Z` |
| CORS | فعال؛ از مرورگر سایت‌های دیگر هم قابل‌فراخوانی است (کلید را در کد عمومی نگذارید!) |

## ۳. مسیرها در یک نگاه

| روش | مسیر | کار | کد موفق |
|---|---|---|---|
| GET | `/health` | سلامت سرویس | 200 |
| POST | `/keys` | دریافت کلید | 201 |
| GET | `/me` | اطلاعات و مصرف کلید | 200 |
| POST | `/links` | ساخت لینک | 201 + `Location` |
| GET | `/links?limit=&offset=` | فهرست | 200 |
| GET | `/links/{code}` | جزئیات | 200 |
| DELETE | `/links/{code}` | حذف | 204 |
| GET | `/links/{code}/stats` | آمار | 200 |

## ۴. نمونه‌کد

### JavaScript (Node 18+ یا مرورگر)
```js
const res = await fetch('{BASE}/api/v1/links', {
  method: 'POST',
  headers: { 'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json' },
  body: JSON.stringify({ url: 'https://example.com/long', alias: 'my-page', expires_in_days: 30 })
});
if (res.status === 201) console.log((await res.json()).short_url);
else console.error((await res.json()).error);
```

### با SDK
```js
const api = new LinkShortSDK.LinkShort({ baseUrl: '{BASE}/api/v1', apiKey: KEY });
try {
  const link = await api.createLink({ url: 'https://example.com/long' });
  console.log(link.short_url, api.rateLimit.remaining);
} catch (e) {
  if (e.code === 'alias_taken') { /* alias دیگری انتخاب کنید */ }
}
```

### PHP
```php
$ch = curl_init('{BASE}/api/v1/links');
curl_setopt_array($ch, [
  CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true,
  CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $key, 'Content-Type: application/json'],
  CURLOPT_POSTFIELDS => json_encode(['url' => 'https://example.com/long']),
]);
$link = json_decode(curl_exec($ch), true);
echo $link['short_url'];
```

### Python
```python
import requests
r = requests.post('{BASE}/api/v1/links',
                  headers={'Authorization': 'Bearer ' + KEY},
                  json={'url': 'https://example.com/long'})
r.raise_for_status()
print(r.json()['short_url'])
```

## ۵. صفحه‌بندی
`GET /links?limit=50&offset=100` — `limit` از ۱ تا ۱۰۰ (پیش‌فرض ۲۰). پاسخ شامل `total` است؛ تا وقتی `offset + items.length < total` صفحه‌ی بعد را بخوانید. متد `listAll()` در SDK همین کار را می‌کند.

## ۶. سقف نرخ
هر کلید ۶۰ درخواست در دقیقه. هر پاسخ این هدرها را دارد: `X-RateLimit-Limit`، `X-RateLimit-Remaining`، `X-RateLimit-Reset` (زمان یونیکس). اگر از سقف عبور کنید، پاسخ **429** و هدر `Retry-After` (ثانیه) برمی‌گردد. توصیه: قبل از تکرار صبر کنید و برای خطاهای مکرر زمان انتظار را افزایش دهید (Exponential Backoff).

## ۷. خطاها
قالب همیشه یکی است: `{"error": {"status", "code", "message", "details"}}`. برنامه‌ی شما باید روی `code` تصمیم بگیرد، نه روی متن پیام.

| کد HTTP | `code` | معنی | چه کنم؟ |
|---|---|---|---|
| 400 | `invalid_json` | بدنه JSON معتبر نیست | قالب بدنه را درست کنید |
| 401 | `missing_api_key` | کلید ارسال نشده | هدر Authorization بگذارید |
| 401 | `invalid_api_key` | کلید اشتباه است | کلید را بررسی/بازسازی کنید |
| 403 | `quota_exceeded` | سقف ۵۰۰ لینک پر شده | لینک‌های قدیمی را حذف کنید |
| 404 | `link_not_found` | لینک نیست یا مال شما نیست | کد را بررسی کنید |
| 404 | `not_found` | مسیر وجود ندارد | نشانی را بررسی کنید |
| 405 | `method_not_allowed` | روش HTTP نادرست (هدر `Allow` را ببینید) | روش را عوض کنید |
| 409 | `alias_taken` | alias قبلاً گرفته شده | alias دیگری بدهید |
| 422 | `validation_error` | ورودی نامعتبر؛ `details` پیام هر فیلد را دارد | فیلدها را اصلاح کنید |
| 429 | `rate_limited` | سقف نرخ پر شده | `Retry-After` ثانیه صبر کنید |
| 500 | `internal_error` / `storage_unavailable` | خطای سرور | بعداً تلاش کنید |

نمونه‌ی خطای 422:
```json
{ "error": { "status": 422, "code": "validation_error", "message": "ورودی نامعتبر است",
             "details": { "url": "فقط پروتکل http و https مجاز است" } } }
```

## ۸. نسخه‌بندی
نسخه در مسیر است (`/api/v1`). تغییرهای سازگار (افزودن فیلد جدید به پاسخ، مسیر جدید) در همان نسخه می‌آیند، پس **فیلدهای ناشناخته را نادیده بگیرید**. تغییر ناسازگار فقط در `/api/v2` انجام می‌شود و `v1` حداقل ۶ ماه بعد از اعلام ادامه می‌یابد.

## ۹. توصیه‌های امنیتی
- کلید را در کد سمت کلاینتِ عمومی (مرورگر کاربران) قرار ندهید؛ از سرور خودتان صدا بزنید.
- کلید را در متغیر محیطی نگه دارید و در Git ثبت نکنید.
- اگر کلید لو رفت، کلید جدید بگیرید و از کلید قدیمی استفاده نکنید.

## ۱۰. پرسش‌های متداول
**آیا می‌شود مقصد یک لینک را عوض کرد؟** خیر؛ لینک را حذف و دوباره بسازید (alias را می‌شود دوباره استفاده کرد).
**لینک‌ها تا کی می‌مانند؟** تا حذف یا انقضا. **اگر Authorization به سرور نرسید؟** از `X-API-Key` استفاده کنید.
