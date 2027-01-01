# 🍏 Fruit Inventory Service

سرویس REST برای مدیریت انبار میوه با استفاده از ساختار داده set در پایتون.

## 📋 فهرست مطالب

- [معرفی](#معرفی)
- [پیش‌نیازها](#پیشنیازها)
- [نصب](#نصب)
- [اجرا](#اجرا)
- [مستندات API](#مستندات-api)
- [ساختار پروژه](#ساختار-پروژه)
- [تست‌ها](#تستها)
- [معماری](#معماری)
- [نکات طراحی](#نکات-طراحی)

---

## معرفی

این سرویس یک میکروسرویس مستقل است که وظیفه‌ی مدیریت انبار میوه را بر عهده دارد.
از ساختار داده set برای ذخیره‌سازی استفاده می‌کند تا:

- ✅ میوه‌های تکراری ذخیره نشوند
- ✅ جستجو سریع باشد (O(1))
- ✅ عملیات مجموعه‌ای (union, difference) امکان‌پذیر باشد

---

## پیش‌نیازها

- Python نسخه‌ی 3.9 یا بالاتر
- pip برای نصب وابستگی‌ها
- curl یا Postman برای تست (اختیاری)

بررسی نسخه‌ی پایتون:

python --version
---

نصب

۱. ساخت محیط مجازی (اختیاری اما توصیه‌شده):

python -m venv venv
۲. فعال‌سازی محیط مجازی:

روی Linux / macOS:

source venv/bin/activate
روی Windows:

venv\Scripts\activate
۳. نصب وابستگی‌ها:

pip install -r requirements.txt
---

اجرا

python fruit_inventory_service.py
پس از اجرا، سرویس روی پورت 5001 در دسترس است:

آدرس توضیح
http://localhost:5001 آدرس اصلی سرویس
http://localhost:5001/apidocs مستندات تعاملی Swagger
http://localhost:5001/health بررسی سلامت سرویس

---

مستندات API

مستندات کامل در فایل API_DOCS.md موجود است.

خلاصه‌ی Endpoints
متد مسیر توضیح
GET /health بررسی سلامت
GET /fruits لیست همه‌ی میوه‌ها
POST /fruits افزودن یک میوه
GET /fruits/\<name> بررسی وجود میوه
DELETE /fruits/\<name> حذف میوه
POST /fruits/bulk افزودن گروهی
GET /fruits/statistics آمار انبار

---

ساختار پروژه

fruit_inventory_service/
├── fruit_inventory_service.py   # کد اصلی
├── requirements.txt              # وابستگی‌ها
├── README.md                     # این فایل
├── API_DOCS.md                   # مستندات API
├── test_service.py               # تست‌های واحد
└── examples.md                   # نمونه‌های اجرایی


تست‌ها

اجرای تست‌های واحد:

pytest test_service.py -v
اجرای یک تست خاص:

pytest test_service.py::test_add_fruit -v


معماری

این سرویس بر اساس الگوی Layered Architecture طراحی شده:

┌──────────────────────────────────┐
│       HTTP Layer (Flask)         │  ← مسیریابی و اعتبارسنجی
├──────────────────────────────────┤
│       Business Logic             │  ← عملیات روی set
├──────────────────────────────────┤
│       Storage (set)              │  ← ذخیره‌سازی در حافظه
└──────────────────────────────────┘
جریان یک درخواست

Client
  │  POST /fruits {"name":"apple"}
  ▼
Flask Router
  │  توزیع به add_fruit()
  ▼
Business Logic
  │  اعتبارسنجی + available_fruits.add()
  ▼
Storage (set)
  │  ذخیره‌سازی
  ▼
Response: 201 {"message":"...", "available":["apple"]}
---

نکات طراحی

چرا set؟

ویژگی مزیت
عدم تکرار هر میوه فقط یک‌بار ذخیره می‌شود
جستجوی O(1) بررسی موجود بودن در زمان ثابت
عملگرهای مجموعه‌ای - و 

چرا JSON؟

· استاندارد صنعتی برای REST
· خوانا برای انسان و ماشین
· سازگار با همه‌ی کلاینت‌ها

مدیریت خطا

همه‌ی پاسخ‌های خطا به شکل زیر برگردانده می‌شوند:

``json
{
  "error": "توضیح خطا"
}

با کد وضعیت مناسب (400, 404, 405, 500).

---

مجوز

این پروژه برای اهداف آموزشی ساخته شده است.

---
