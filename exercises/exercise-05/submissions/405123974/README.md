# Library Management System
نام و نام خانوادگی: محمد مهدی امام هادی
شمارهی دانشجویی: 405123974
زبان برنامه نویسی و نسخه: Python & Javascript

در این پروژه دو سرویس داریم:

- **Book Service:** نوشته‌شده با Python و FastAPI
- **Borrow Service:** نوشته‌شده با JavaScript و Node.js و Express

این دو سرویس از طریق HTTP و با استفاده از JSON با یکدیگر ارتباط برقرار می‌کنند.

## ساختار پروژه

```
library-system/
│
├── book-service/
│   ├── main.py
│   └── requirements.txt
│
├── borrow-service/
│   ├── src/
│   │   └── index.js
│   └── package.json
│
├── .gitignore
└── README.md
```

## پیش‌نیازها

قبل از شروع، مطمئن شوید موارد زیر روی سیستم شما نصب شده‌اند:

- [Python 3.13](https://www.python.org/downloads/)
- [Node.js](https://nodejs.org/en/download/)
- [Git](https://git-scm.com/downloads/) (اختیاری، برای دریافت پروژه)

برای بررسی نصب بودن آن‌ها، دستورات زیر را در ترمینال اجرا کنید:

```
python --version
node --version
npm --version
```

## راه‌اندازی پروژه

### 1. دریافت پروژه

اگر از Git استفاده می‌کنید:

```
git clone <repository-url>
cd library-system
```

در غیر این صورت می‌توانید پروژه را دانلود و وارد پوشه آن شوید.

### 2. راه‌اندازی Book Service

ابتدا وارد پوشه سرویس Book شوید:

```
cd book-service
```

یک محیط مجازی Python ایجاد کنید:

```
python -m venv venv
```

فعال‌سازی محیط مجازی:

**Windows (PowerShell):**

```
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```
source venv/bin/activate
```

نصب وابستگی‌ها:

```
pip install -r requirements.txt
```

اگر فایل `requirements.txt` هنوز ایجاد نشده، محتوای زیر را داخل آن قرار دهید:

```
fastapi
uvicorn
```

اجرای سرویس:

```
uvicorn main:app --reload --port 8001
```

حالا Book Service روی آدرس زیر اجرا شده است:

```
http://localhost:8001
```

همچنین می‌توانید مستندات API را از طریق Swagger مشاهده کنید:

```
http://localhost:8001/docs
```

### 3. راه‌اندازی Borrow Service

یک ترمینال جدید باز کنید و وارد پوشه پروژه شوید.

سپس:

```
cd borrow-service
```

نصب وابستگی‌ها:

```
npm install
```

اجرای سرویس:

```
node src/index.js
```

اگر همه‌چیز درست پیش برود، پیام زیر را مشاهده خواهید کرد:

```
Borrow Service running on port 8002
```

حالا Borrow Service روی آدرس زیر در دسترس است:

```
http://localhost:8002
```

## نحوه استفاده از سرویس‌ها

بعد از اجرای هر دو سرویس، می‌توانید درخواست‌های زیر را آزمایش کنید.

### مشاهده تمام کتاب‌ها

```
GET http://localhost:8001/books
```

### دریافت اطلاعات یک کتاب

```
GET http://localhost:8001/books/1
```

### امانت گرفتن یک کتاب

```
POST http://localhost:8002/borrow/1
```

### مشاهده سوابق امانت

```
GET http://localhost:8002/borrows
```

برای ارسال درخواست‌ها می‌توانید از ابزارهایی مثل `curl`، [Postman](https://www.postman.com/) یا افزونه REST Client در VS Code استفاده کنید.

مثلاً با PowerShell:

```
curl.exe -X POST http://localhost:8002/borrow/1
```

## نحوه ارتباط سرویس‌ها

یکی از اهداف اصلی این پروژه، نمایش نحوه ارتباط Serviceهایی است که با زبان‌های مختلف نوشته شده‌اند.

فرآیند امانت گرفتن یک کتاب به این شکل است:

1. کاربر درخواست امانت گرفتن کتاب را به Borrow Service ارسال می‌کند.
2. Borrow Service با استفاده از HTTP به Book Service درخواست می‌دهد.
3. Book Service اطلاعات کتاب را در قالب JSON برمی‌گرداند.
4. Borrow Service اطلاعات دریافتی را بررسی می‌کند.
5. در صورت موجود بودن کتاب، یک رکورد امانت ایجاد می‌شود و نتیجه به کاربر برمی‌گردد.

به این ترتیب، دو سرویس بدون نیاز به شناخت زبان برنامه‌نویسی یکدیگر با هم ارتباط برقرار می‌کنند.

## نکته

این پروژه صرفاً یک نمونه آموزشی و ساده است. اطلاعات فعلی در حافظه نگهداری می‌شوند و با متوقف شدن سرویس‌ها از بین می‌روند.

همچنین در نسخه فعلی، وضعیت موجود بودن کتاب پس از امانت گرفتن تغییر نمی‌کند و هنوز برای استفاده در محیط واقعی آماده نیست.