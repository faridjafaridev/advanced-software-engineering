# 📖 مستندات کامل API

مستندات تفصیلی تمام Endpoints سرویس انبار میوه.

**Base URL:** `http://localhost:5001`

**Content-Type:** `application/json`

---

## فهرست Endpoints

1. [بررسی سلامت](#1-بررسی-سلامت)
2. [لیست میوه‌ها](#2-لیست-میوهها)
3. [افزودن میوه](#3-افزودن-میوه)
4. [بررسی وجود میوه](#4-بررسی-وجود-میوه)
5. [حذف میوه](#5-حذف-میوه)
6. [افزودن گروهی](#6-افزودن-گروهی)
7. [آمار انبار](#7-آمار-انبار)
8. [کدهای خطا](#کدهای-خطا)

---

## 1. بررسی سلامت

بررسی می‌کند که سرویس زنده و آماده‌ی پاسخ‌دهی است.

| مورد | مقدار |
|------|--------|
| **URL** | `/health` |
| **Method** | `GET` |
| **Auth** | ندارد |

**پاسخ موفق (200):**
# 📖 مستندات کامل API

مستندات تفصیلی تمام Endpoints سرویس انبار میوه.

**Base URL:** `http://localhost:5001`

**Content-Type:** `application/json`

---

## فهرست Endpoints

1. [بررسی سلامت](#1-بررسی-سلامت)
2. [لیست میوه‌ها](#2-لیست-میوهها)
3. [افزودن میوه](#3-افزودن-میوه)
4. [بررسی وجود میوه](#4-بررسی-وجود-میوه)
5. [حذف میوه](#5-حذف-میوه)
6. [افزودن گروهی](#6-افزودن-گروهی)
7. [آمار انبار](#7-آمار-انبار)
8. [کدهای خطا](#کدهای-خطا)

---

## 1. بررسی سلامت

بررسی می‌کند که سرویس زنده و آماده‌ی پاسخ‌دهی است.

| مورد | مقدار |
|------|--------|
| **URL** | `/health` |
| **Method** | `GET` |
| **Auth** | ندارد |

**پاسخ موفق (200):**

```json
{
  "status": "ok",
  "service": "fruit-inventory"
}
```


---

2. لیست میوه‌ها

برگرداندن تمام میوه‌های موجود در انبار.

مورد مقدار
URL /fruits
Method GET
Auth ندارد

پاسخ موفق (200):
```json
json
{
  "count": 3,
  "fruits": ["apple", "banana", "orange"]
}
```


سناریوی خالی:
```json
json
{
  "count": 0,
  "fruits": []
}
```

---

3. افزودن میوه

افزودن یک میوه‌ی جدید به انبار.

مورد مقدار
URL /fruits
Method POST
Auth ندارد

بدنه‌ی درخواست:

فیلد نوع اجباری توضیح
name string ✅ نام میوه

نمونه‌ی درخواست:
```bash
curl -X POST http://localhost:5001/fruits \
  -H "Content-Type: application/json" \
  -d '{"name": "apple"}'
```


پاسخ موفق (201):
```json
json
{
  "message": "«apple» اضافه شد",
  "name": "apple",
  "available": ["apple"]
}
```

پاسخ تکراری (201):
```json
{
  "message": "«apple» از قبل موجود بود",
  "name": "apple",
  "available": ["apple"]
}
```


💡 نکته: set تکراری ذخیره نمی‌کند، اما پاسخ همچنان 201 است.

پاسخ خطا (400) — نام خالی:
```json
json
{
  "error": "نام میوه الزامی است"
}
```

---

4. بررسی وجود میوه

بررسی می‌کند که آیا یک میوه‌ی خاص در انبار هست یا نه.

مورد مقدار
URL /fruits/\<name>
Method GET

پارامترهای مسیر:

پارامتر نوع توضیح
name string نام میوه

پاسخ موفق (200):
```josn
{
  "name": "apple",
  "available": true
}
```


میوه‌ی ناموجود (200):

```json
{
  "name": "mango",
  "available": false
}
```

⚠️ توجه: این endpoint حتی برای میوه‌ی ناموجود هم کد 200 برمی‌گرداند؛ فقط فیلد available تغییر می‌کند.

---

5. حذف میوه

حذف یک میوه از انبار.

مورد مقدار
URL /fruits/<name>
Method DELETE

نمونه‌ی درخواست:
```bash
curl -X DELETE http://localhost:5001/fruits/apple
```

پاسخ موفق (200):
```json
{
  "message": "«apple» حذف شد",
  "available": []
}
```

میوه‌ی ناموجود (404):
```json
{
  "error": "«mango» یافت نشد"
}
```
---

6. افزودن گروهی

افزودن چند میوه با یک درخواست.

مورد مقدار
URL /fruits/bulk
Method POST

بدنه‌ی درخواست:

فیلد نوع اجباری توضیح
names array<string> ✅ لیست نام میوه‌ها

نمونه‌ی درخواست:
```bash
curl -X POST http://localhost:5001/fruits/bulk \
  -H "Content-Type: application/json" \
  -d '{"names": ["apple", "banana", "apple"]}'
```


پاسخ موفق (201):
```json
{
  "added": ["apple", "banana"],
  "skipped": ["apple"],
  "available": ["apple", "banana"]
}
```

💡 نکته: میوه‌های تکراری در skipped قرار می‌گیرند.

پاسخ خطا (400):
```json
{
  "error": "لیست names الزامی است"
}
```
---

7. آمار انبار

دریافت گزارش آماری.

مورد مقدار
URL /fruits/statistics
Method GET

پاسخ موفق (200):
```json
{
  "total": 3,
  "empty": false,
  "fruits": ["apple", "banana", "orange"]
}
```
---

کدهای خطا

کد معنی چه زمانی برگردانده می‌شود
200 OK درخواست موفق
201 Created منبع با موفقیت ایجاد شد
400 Bad Request ورودی نامعتبر
404 Not Found مسیر یا منبع یافت نشد
405 Method Not Allowed متد HTTP پشتیبانی نمی‌شود
500 Internal Server Error خطای داخلی سرور

ساختار خطاها:

همه‌ی خطاها به شکل زیر هستند:
```json
{
  "error": "توضیح خطا"
}
```

---
