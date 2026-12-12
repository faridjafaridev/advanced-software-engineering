# سیستم مدیریت کارگردان و فیلم

هدف پروژه، نمایش سه مفهوم در مهندسی نرم‌افزار است:

1. طراحی یک کامپوننت قابل استفاده مجدد با JavaScript.
2. پیاده‌سازی یک کامپوننت بر اساس استاندارد CORBA با زبان Java.
3. طراحی یک برنامه مبتنی بر معماری سرویس‌گرا شامل دو سرویس مستقل با زبان‌های برنامه‌نویسی متفاوت.

## ساختار پروژه

director-movie-system/
│
├── component-any-language/
│   ├── MovieComponent.js
│   └── test.js
│
├── corba-movie-component/
│   ├── pom.xml
│   └── src/
│
├── director-service/
│   ├── server.js
│   └── package.json
│
├── movie-service/
│   ├── main.py
│   └── requirements.txt
│
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
│
└── README.md


# بخش اول: کامپوننت قابل استفاده مجدد با JavaScript

## MovieComponent

در این بخش یک کامپوننت ساده و قابل استفاده مجدد با زبان JavaScript پیاده‌سازی شده است.

**تکنولوژی‌های استفاده‌شده:**
- JavaScript
- Node.js

### نحوه اجرا

ابتدا ترمینال را باز کرده و وارد پوشه زیر شوید:

```bash
cd component-any-language
```

سپس دستور زیر را اجرا کنید:

```bash
node test.js
```

# بخش دوم: پیاده‌سازی کامپوننت بر اساس استاندارد CORBA

## CORBA MovieService

در این بخش یک کامپوننت بر اساس استاندارد CORBA پیاده‌سازی شده است.

رابط این کامپوننت با استفاده از IDL (زبان تعریف رابط) مشخص شده است.

**تکنولوژی‌های استفاده‌شده:**
- Java 17
- CORBA
- JacORB 3.9
- Maven
- IDL

### نحوه اجرا

وارد پوشه پروژه CORBA شوید:

```bash
cd corba-movie-component
```

پروژه را کامپایل کنید:

```bash
mvn clean compile
```

سپس مسیر کتابخانه‌های موردنیاز را ایجاد کنید:

```bash
mvn dependency:build-classpath -Dmdep.outputFile=target/classpath.txt
```

### اجرای Server

در ترمینال PowerShell دستورهای زیر را اجرا کنید:

```powershell
$cp = "target\classes;" + (Get-Content target\classpath.txt -Raw)
java -cp "$cp" MovieServer
```

ترمینال Server را باز نگه دارید.

### اجرای Client

یک ترمینال جدید باز کنید و وارد همان پوشه پروژه شوید. سپس اجرا کنید:

```powershell
$cp = "target\classes;" + (Get-Content target\classpath.txt -Raw)
java -cp "$cp" MovieClient
```

خروجی مورد انتظار:

```text
Movie: Interstellar
Director: Christopher Nolan
```

# بخش سوم: برنامه مبتنی بر معماری سرویس‌گرا

## DirectorService و MovieService

در این بخش یک برنامه سرویس‌گرا شامل دو سرویس مستقل پیاده‌سازی شده است. هر سرویس با یک زبان برنامه‌نویسی متفاوت توسعه داده شده است.

### ۱. DirectorService

این سرویس با استفاده از JavaScript، Node.js و فریم‌ورک Express توسعه داده شده است.

امکانات اصلی آن عبارت‌اند از:

- دریافت فهرست تمام کارگردان‌ها.
- جست‌وجوی کارگردان بر اساس نام.

**تکنولوژی‌های استفاده‌شده:**
- JavaScript
- Node.js
- Express

**پورت:** 3000

### ۲. MovieService

این سرویس با استفاده از زبان Python و فریم‌ورک FastAPI توسعه داده شده است.

امکانات اصلی آن عبارت‌اند از:

- دریافت فهرست تمام فیلم‌ها.
- جست‌وجوی فیلم بر اساس عنوان.
- دریافت فیلم‌های مربوط به یک کارگردان.

**تکنولوژی‌های استفاده‌شده:**
- Python
- FastAPI
- Uvicorn

**پورت:** 8000

## نحوه ارتباط بین سرویس‌ها

این دو سرویس به صورت مستقل اجرا می‌شوند، اما از طریق درخواست‌های HTTP با یکدیگر ارتباط برقرار می‌کنند.
When a user searches for movies by a specific director, MovieService sends an HTTP request to DirectorService.

DirectorService returns the director's information in JSON format. MovieService then uses this information to find the movies associated with that director.



## نحوه اجرای برنامه

برای استفاده از قابلیت ارتباط بین سرویس‌ها، هر دو سرویس باید هم‌زمان در حال اجرا باشند.

### مرحله اول: اجرای DirectorService

یک ترمینال باز کنید و وارد پوشه DirectorService شوید:

```bash
cd director-service
npm install
node server.js
```

این سرویس در آدرس زیر اجرا می‌شود:

`http://localhost:3000`

### مرحله دوم: اجرای MovieService

یک ترمینال جدید باز کنید و وارد پوشه MovieService شوید:

```bash
cd movie-service
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

این سرویس در آدرس زیر اجرا می‌شود:

`http://127.0.0.1:800