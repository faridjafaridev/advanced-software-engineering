# تمرین ۶: سامانه سرویس‌گرای فروشگاه کتاب با ۳ وب‌سرویس مستقل REST

**نام و نام خانوادگی:** مرتضی نبوی

**شماره دانشجویی:** 405119210

**زبان برنامه‌نویسی و نسخه:** Python 3.15 (Flask)

## معرفی

این پروژه یک برنامه نرم‌افزاری سرویس‌گرا (SOA) برای مدیریت فروشگاه کتاب و ثبت سفارش است که از ۳ وب‌سرویس مستقل REST با فریم‌ورک Flask تشکیل شده است:

1. **سرویس کاتالوگ و انبار (`catalog_service/app.py`) — پورت `5001`**
   - مدیریت کتاب‌ها و موجودی انبار در دیتابیس `catalog.db`
   - مسیرها: `GET /books`، `POST /books`، `GET /books/<id>`، `PATCH /books/<id>/stock`
2. **سرویس قیمت‌گذاری و تخفیف (`pricing_service/app.py`) — پورت `5002`**
   - محاسبه جمع کل، اعمال کد تخفیف (`BOOK10` با ۱۰٪ و `STUDENT20` با ۲۰٪) و مالیات ۹٪
   - مسیرها: `GET /discounts`، `POST /calculate`
3. **سرویس ثبت و مدیریت سفارش (`order_service/app.py`) — پورت `5003`**
   - هماهنگ‌کننده اصلی که هنگام ثبت یا لغو سفارش، به‌صورت REST با هر دو سرویس کاتالوگ و قیمت‌گذاری ارتباط برقرار می‌کند و سفارش‌ها را در `orders.db` ذخیره می‌کند.
   - مسیرها: `GET /orders`، `GET /orders/<id>`، `POST /orders`، `DELETE /orders/<id>`

## روش اجرای برنامه

نصب پیش‌نیازها:

```bash
pip install -r requirements.txt
```

هر سرویس را در یک ترمینال جداگانه اجرا کنید:

```bash
python catalog_service/app.py
python pricing_service/app.py
python order_service/app.py
```

## نمونه تست با curl

مشاهده کتاب‌ها:

```bash
curl http://127.0.0.1:5001/books
```

ثبت سفارش با همکاری هر ۳ سرویس:

```bash
curl -X POST http://127.0.0.1:5003/orders -H "Content-Type: application/json" -d "{\"customer_name\": \"مرتضی نبوی\", \"book_id\": 1, \"quantity\": 2, \"discount_code\": \"STUDENT20\"}"
```

لغو سفارش و برگشت موجودی انبار:

```bash
curl -X DELETE http://127.0.0.1:5003/orders/1
```

## اجرای تست‌های یکپارچه

```bash
python test_app.py
```
