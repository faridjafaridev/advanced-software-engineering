# پروژه فروش بازی با معماری سرویس‌گرا

این پروژه یک برنامه ساده با معماری سرویس‌گرا (Service-Oriented
Architecture) است که از دو سرویس مستقل تشکیل شده است. این دو سرویس با
زبان‌های متفاوت نوشته شده‌اند و از طریق HTTP و JSON با یکدیگر ارتباط
برقرار می‌کنند:

-   **Game Service:** نوشته‌شده با Java؛ اطلاعات بازی‌ها و تعداد فروش را
    مدیریت می‌کند.
-   **Order Service:** نوشته‌شده با Python و Flask؛ درخواست خرید را بررسی
    و سفارش را ثبت می‌کند.

هر سرویس به‌صورت مستقل روی Render مستقر (Deploy) شده است.

## آدرس سرویس‌های آنلاین

  ---------------------------------------------------------------------------------------------------------
  سرویس                   زبان                    آدرس
  ----------------------- ----------------------- ---------------------------------------------------------
  Game Service            Java                    https://advanced-software-engineering-vr0k.onrender.com

  Order Service           Python / Flask          https://advanced-software-engineering-1.onrender.com
  ---------------------------------------------------------------------------------------------------------

## ساختار فایل‌ها در مخزن

فایل‌های این پروژه در مسیر زیر از مخزن GitHub قرار دارند:

``` text
exercises/
└── exercise-06/
    └── submissions/
        └── 405119227/
            ├── Dockerfile
            ├── GameService.java
            ├── Main.java
            ├── order_service.py
            ├── requirements.txt
            └── README.md
```

## سرویس‌ها چگونه با هم کار می‌کنند؟

هنگامی که کاربر درخواست خرید را به Order Service می‌فرستد:

1.  سرویس سفارش با استفاده از شناسه بازی، از Game Service اطلاعات بازی
    را دریافت می‌کند.
2.  اگر بازی وجود نداشته باشد، پاسخ خطای `404` برمی‌گردد.
3.  اگر بازی هنوز منتشر نشده باشد، پاسخ خطای `400` برمی‌گردد.
4.  اگر بازی قابل خرید باشد، Order Service از Game Service می‌خواهد تعداد
    فروش را افزایش دهد.
5.  سپس سفارش در Order Service ثبت می‌شود.

ارتباط بین دو سرویس با درخواست HTTP و پاسخ JSON انجام می‌شود؛ بنابراین
لازم نیست هر دو سرویس با یک زبان برنامه‌نویسی نوشته شوند.

## مسیرهای API

### Game Service

پایه آدرس:

`https://advanced-software-engineering-vr0k.onrender.com`

  مسیر              کاربرد
  ----------------- -----------------------------------
  `/`               بررسی فعال بودن سرویس
  `/games`          دریافت فهرست بازی‌ها
  `/games/1`        دریافت اطلاعات بازی با شناسه ۱
  `/games/1/sell`   افزایش تعداد فروش بازی با شناسه ۱

نمونه لینک‌ها:

-   [صفحه اصلی Game
    Service](https://advanced-software-engineering-vr0k.onrender.com/)
-   [فهرست
    بازی‌ها](https://advanced-software-engineering-vr0k.onrender.com/games)
-   [اطلاعات بازی شماره
    ۱](https://advanced-software-engineering-vr0k.onrender.com/games/1)

### Order Service

پایه آدرس:

`https://advanced-software-engineering-1.onrender.com`

  مسیر              کاربرد
  ----------------- --------------------------------------
  `/`               بررسی فعال بودن سرویس
  `/orders`         مشاهده سفارش‌های ثبت‌شده
  `/orders/ali/1`   ثبت خرید بازی شماره ۱ برای کاربر ali

نمونه لینک‌ها:

-   [صفحه اصلی Order
    Service](https://advanced-software-engineering-1.onrender.com/)
-   [مشاهده
    سفارش‌ها](https://advanced-software-engineering-1.onrender.com/orders)
-   [خرید بازی شماره ۱ توسط
    ali](https://advanced-software-engineering-1.onrender.com/orders/ali/1)

## بازی‌های نمونه

    شناسه نام بازی       قیمت وضعیت انتشار
  ------- ------------ ------ --------------
        1 Elden Ring       60 منتشر شده
        2 FIFA 25          50 منتشر شده
        3 GTA 7            70 منتشر نشده

## اجرای پروژه روی کامپیوتر شخصی

برای اجرای پروژه به Java 17 یا بالاتر و Python نیاز است. ابتدا ترمینال
را در پوشه پروژه باز کنید؛ یعنی پوشه‌ای که فایل‌های `Dockerfile`،
`Main.java` و `order_service.py` در آن قرار دارند.

### ۱. اجرای Game Service

``` bash
javac *.java
java Main
```

سرویس بازی به‌صورت پیش‌فرض روی این آدرس اجرا می‌شود:

`http://localhost:5001`

### ۲. اجرای Order Service

در یک ترمینال جداگانه، از همان پوشه پروژه اجرا کنید:

``` bash
pip install -r requirements.txt
python order_service.py
```

سرویس سفارش به‌صورت پیش‌فرض روی این آدرس اجرا می‌شود:

`http://localhost:5002`

در اجرای محلی، Order Service به‌صورت پیش‌فرض به `http://localhost:5001`
متصل می‌شود. برای تغییر آدرس Game Service می‌توان متغیر محیطی
`GAME_SERVICE_URL` را تنظیم کرد.

## استقرار روی Render

هر دو سرویس از یک مخزن GitHub و از مسیر پوشه همین پروژه ساخته شده‌اند.
مسیر پروژه در مخزن:

`exercises/exercise-06/submissions/405119227`

### مرحله اول: استقرار Game Service (Java)

1.  وارد [Render](https://render.com/) شوید.
2.  گزینه **New** و سپس **Web Service** را انتخاب کنید.
3.  مخزن GitHub با نام `advanced-software-engineering` را متصل کنید.
4.  شاخه `exercise-06` را انتخاب کنید.
5.  تنظیمات سرویس را به شکل زیر قرار دهید:

  گزینه                مقدار
  -------------------- -----------------------------------------------
  Name                 `advanced-software-engineering` یا نام دلخواه
  Branch               `exercise-06`
  Root Directory       `exercises/exercise-06/submissions/405119227`
  Runtime / Language   Docker
  Dockerfile Path      `Dockerfile`

6.  سرویس را Deploy کنید.
7.  پس از اینکه وضعیت سرویس `Live` شد، آدرس عمومی آن را کپی کنید.

Dockerfile فایل‌های Java را کامپایل و برنامه `Main` را اجرا می‌کند. برنامه
پورت را از متغیر محیطی `PORT` دریافت می‌کند و روی `0.0.0.0` گوش می‌دهد.

### مرحله دوم: استقرار Order Service (Python)

1.  در Render یک **Web Service** جدید بسازید و همان مخزن GitHub را
    انتخاب کنید.
2.  شاخه `exercise-06` را انتخاب کنید.
3.  تنظیمات را به شکل زیر قرار دهید:

  گزینه                مقدار
  -------------------- -------------------------------------------------
  Name                 `advanced-software-engineering-1` یا نام دلخواه
  Branch               `exercise-06`
  Root Directory       `exercises/exercise-06/submissions/405119227`
  Runtime / Language   Python 3
  Build Command        `pip install -r requirements.txt`
  Start Command        `gunicorn order_service:app`

4.  در بخش **Environment Variables** یک متغیر محیطی اضافه کنید:

  -----------------------------------------------------------------------------------------------
  Key                                 Value
  ----------------------------------- -----------------------------------------------------------
  `GAME_SERVICE_URL`                  `https://advanced-software-engineering-vr0k.onrender.com`

  -----------------------------------------------------------------------------------------------

مقدار `GAME_SERVICE_URL` باید آدرس واقعی و عمومی Game Service باشد؛ در
این پروژه مقدار بالا آدرس سرویس مستقرشده است. در انتها Order Service را
Deploy کنید.

**نکته:** اگر آدرس Game Service در آینده تغییر کرد، مقدار
`GAME_SERVICE_URL` را در تنظیمات Order Service نیز به‌روزرسانی و سرویس را
مجدداً Deploy کنید.

## تست سرویس‌های آنلاین

پس از اینکه هر دو سرویس در Render وضعیت `Live` داشتند، تست‌ها را به ترتیب
انجام دهید:

  ---------------------------------------------------------------------------------------------------------------------------
  تست                     لینک                                                                        نتیجه مورد انتظار
  ----------------------- --------------------------------------------------------------------------- -----------------------
  بررسی Game Service      [باز کردن](https://advanced-software-engineering-vr0k.onrender.com/)        پیام فعال بودن سرویس
                                                                                                      بازی

  دریافت فهرست بازی‌ها     [باز کردن](https://advanced-software-engineering-vr0k.onrender.com/games)   نمایش بازی‌ها

  بررسی Order Service     [باز کردن](https://advanced-software-engineering-1.onrender.com/)           پیام فعال بودن سرویس
                                                                                                      سفارش

  خرید بازی منتشرشده      [باز                                                                        ثبت خرید موفق
                          کردن](https://advanced-software-engineering-1.onrender.com/orders/ali/1)    

  مشاهده سفارش‌ها          [باز کردن](https://advanced-software-engineering-1.onrender.com/orders)     نمایش سفارش ثبت‌شده

  خرید بازی منتشرنشده     [باز                                                                        خطای `400`
                          کردن](https://advanced-software-engineering-1.onrender.com/orders/ali/3)    

  خرید بازی ناموجود       [باز                                                                        خطای `404`
                          کردن](https://advanced-software-engineering-1.onrender.com/orders/ali/99)   
  ---------------------------------------------------------------------------------------------------------------------------

برای بررسی افزایش تعداد فروش، پس از خرید موفق دوباره [فهرست
بازی‌ها](https://advanced-software-engineering-vr0k.onrender.com/games)
را باز کنید و مقدار `sales` بازی شماره ۱ را بررسی کنید.

## نکته‌های مهم

-   **خواب سرویس در پلن رایگان:** ممکن است سرویس پس از مدتی بی‌استفاده
    بودن به حالت خواب برود. در این حالت اولین درخواست ممکن است با تأخیر
    پاسخ داده شود.
-   **ذخیره‌سازی موقت:** سفارش‌ها و تعداد فروش‌ها در حافظه برنامه نگهداری
    می‌شوند و با راه‌اندازی مجدد سرویس ممکن است پاک شوند. برای نگهداری
    دائمی داده‌ها باید دیتابیس اضافه شود.
-   **استفاده از GET برای خرید:** در نسخه فعلی، مسیر ثبت خرید با متد GET
    پیاده‌سازی شده است تا بتوان آن را با مرورگر آزمایش کرد. در یک سامانه
    واقعی بهتر است عملیات خرید با متد POST انجام شود.
-   **وابستگی سرویس سفارش به سرویس بازی:** Order Service برای بررسی بازی
    و ثبت فروش به Game Service نیاز دارد. اگر درخواست خرید با خطا مواجه
    شد، ابتدا در دسترس بودن Game Service و مقدار `GAME_SERVICE_URL` را
    بررسی کنید.
-   **استقلال زبان‌ها:** دو سرویس با زبان‌های متفاوت نوشته شده‌اند، اما به
    دلیل استفاده از رابط HTTP و قالب JSON می‌توانند با یکدیگر تعامل داشته
    باشند.
