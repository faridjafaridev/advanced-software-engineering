# تمرین ۵: برنامه سرویس‌گرا (SOA) با دو سرویس مستقل

**نام و نام خانوادگی:** مرتضی نبوی

**شماره دانشجویی:** 405119210

**زبان‌های برنامه‌نویسی:** Python 3.15 (Flask) و Node.js

## معرفی

این برنامه از دو سرویس کاملاً مستقل با دو زبان مختلف تشکیل شده است:
1. **سرویس تبدیل ارز (`currency_service/server.js`)** با زبان **JavaScript (Node.js)** روی پورت `5001`
2. **سرویس ثبت سفارش (`order_service/app.py`)** با زبان **Python (Flask)** روی پورت `5000` که از طریق HTTP با سرویس اول ارتباط برقرار می‌کند.

## روش اجرای برنامه

نصب پیش‌نیازهای پایتون:

```bash
pip install -r requirements.txt
```

اجرای سرویس اول (Node.js):

```bash
node currency_service/server.js
```

اجرای سرویس دوم (Python Flask) در ترمینال جداگانه:

```bash
python order_service/app.py
```

## تست در مرورگر

```text
http://127.0.0.1:5001/convert?usd=100
http://127.0.0.1:5000/order?product=laptop&usd=100
```

اجرای تست یکپارچه هر دو سرویس:

```bash
python test_app.py
```
