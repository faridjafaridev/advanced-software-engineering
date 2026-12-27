# TaskMart

سامانه‌ی فروشگاه و مدیریت وظیفه با معماری سرویس‌گرا

- **نام و نام خانوادگی:** پرهام نظری پورکیائی
- **شماره‌ی دانشجویی:** 405121053
- **درس:** مهندسی نرم‌افزار پیشرفته
- **زبان برنامه‌نویسی و نسخه:** Python 3.10 یا بالاتر
- **ابزارها:** FastAPI، SQLAlchemy، SQLite، JWT

## روش اجرای برنامه

دستورها برای PowerShell در ویندوز هستند:

```powershell
cd TaskMart
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

سپس مستندات API در `http://localhost:8000/docs` و وضعیت دروازه در `http://localhost:8000/health` در دسترس است.

## اجرای تست‌ها

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## سرویس‌ها

| سرویس | مسیر در دروازه | پورت در اجرای مستقل |
|---|---|---|
| کاربران | `/api/v1/users` | 8001 |
| محصولات | `/api/v1/products` | 8002 |
| سفارش‌ها | `/api/v1/orders` | 8003 |
| موجودی | `/api/v1/inventory` | 8004 |
| اطلاع‌رسانی | `/api/v1/notifications` | 8005 |

مستندات هر سرویس در مسیر خودش و با پسوند `/docs` باز می‌شود؛ مثلاً `http://localhost:8000/api/v1/users/docs`.

اجرای مستقل یک سرویس:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.user.main:app --port 8001
```

## مسیرهای اصلی API

| کار | متد و مسیر در دروازه |
|---|---|
| ثبت‌نام | `POST /api/v1/users/users` |
| ورود و دریافت توکن | `POST /api/v1/users/auth/login` |
| ثبت محصول | `POST /api/v1/products/products` |
| تنظیم موجودی | `POST /api/v1/inventory/inventory/adjust` |
| رزرو کالا | `POST /api/v1/inventory/inventory/reserve` |
| ثبت سفارش | `POST /api/v1/orders/orders` |
| ساخت اطلاعیه | `POST /api/v1/notifications/notifications` |

برای رزرو کالا `product_id`، `user_id` و `quantity` و برای ثبت سفارش `user_id` و فهرست `items` لازم است. قالب کامل درخواست‌ها در `/docs` هر سرویس آمده است.

## نکات

- پایگاه داده در `data/app.db` ساخته می‌شود.
- همه‌ی سرویس‌ها از یک پایگاه داده‌ی مشترک استفاده می‌کنند.
- کلید امضای توکن از متغیر محیطی `SECRET_KEY` خوانده می‌شود. مقدار پیش‌فرض فقط برای اجرای محلی است.
