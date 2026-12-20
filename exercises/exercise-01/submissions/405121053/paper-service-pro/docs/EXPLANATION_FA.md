# راهنمای کامل پروژه Paper Service (برای ارائه کلاسی)

## ۱. پروژه چیست؟
یک سرویس **REST API** برای مدیریت مقالات پژوهشی: ثبت‌نام و ورود، ایجاد/ویرایش/حذف مقاله (فقط توسط صاحب مقاله)، جستجو، فیلتر، مرتب‌سازی، صفحه‌بندی و آمار تجمیعی (تعداد مقاله در هر سال، پرتکرارترین تگ‌ها و نویسنده‌ها).

مسئله‌ای که حل می‌کند: یک **قرارداد (API)** بین کلاینت (وب، موبایل، اسکریپت داده‌کاوی) و سرور که مستقل از رابط کاربری باشد.

## ۲. چرا Python و FastAPI؟ (و چرا نه Java)
| معیار | Python + FastAPI | Java + Spring Boot |
|---|---|---|
| ارتباط با داده‌کاوی/ML | مستقیم (pandas، scikit-learn، PyTorch) | نیاز به پل/سرویس جدا |
| سرعت توسعه | بالا، کد کم | کد بیشتر، پیکربندی بیشتر |
| مستندات خودکار | Swagger/OpenAPI داخلی | با کتابخانه اضافه |
| عملکرد | بسیار خوب (ASGI، async) | عالی (JVM) |
| کاربرد غالب | پژوهش، استارتاپ، AI | بانک‌ها و سازمان‌های بزرگ |

FastAPI از **type hint**های پایتون برای اعتبارسنجی ورودی (Pydantic) و تولید خودکار مستندات استفاده می‌کند.

## ۳. REST در برابر SOAP
- **REST**: سبک معماری روی HTTP؛ منابع با URL (`/papers/5`) و متدهای `GET/POST/PATCH/DELETE`؛ معمولاً JSON؛ سبک، cacheپذیر، ساده.
- **SOAP**: پروتکل پیام‌رسانی بر پایه XML با قرارداد سخت‌گیر **WSDL**، دارای استانداردهای امنیتی (WS-Security)؛ سنگین‌تر و رایج در سیستم‌های بانکی/سازمانی قدیمی.
- انتخاب ما REST است چون سبک‌تر است و ابزارهای مدرن (Swagger، موبایل، وب) مستقیم از آن پشتیبانی می‌کنند. برای مصرف یک سرویس SOAP موجود از کتابخانه `zeep` استفاده می‌شود.

## ۴. معماری لایه‌ای (Layered / Clean Architecture)
```mermaid
flowchart LR
    C[Client] --> R[API Router + Pydantic DTO]
    R --> S[Service<br/>business rules]
    S --> P[(Repository<br/>interface)]
    P --> A[SQLAlchemy adapter]
    A --> D[(SQLite)]
    S --> E[Domain entities<br/>+ exceptions]
```
| لایه | پوشه | مسئولیت | چه چیزی را **نمی‌داند** |
|---|---|---|---|
| Domain | `app/domain` | موجودیت‌ها، خطاهای کسب‌وکار | HTTP، SQL، فریم‌ورک |
| Service | `app/services` | قوانین: نرمال‌سازی، مالکیت | HTTP، SQL |
| Repository | `app/repositories` | دسترسی به داده (interface + پیاده‌سازی) | HTTP |
| API | `app/api` | HTTP، اعتبارسنجی، احراز هویت | SQL |
| Core/DB | `app/core`, `app/db` | تنظیمات، امنیت، اتصال به دیتابیس | منطق کسب‌وکار |

**قانون وابستگی:** وابستگی‌ها فقط به سمت داخل (Domain) است. Service به *interface* مخزن وابسته است، نه به SQLAlchemy.

## ۵. الگوهای طراحی و اصول استفاده‌شده
1. **Repository Pattern**: منطق ذخیره‌سازی پشت یک interface (`PaperRepository`) پنهان است. مزیت: تعویض SQLite با PostgreSQL بدون تغییر در service، و تست بدون دیتابیس (`tests/test_service_unit.py` از یک Fake استفاده می‌کند).
2. **Dependency Injection**: `Depends(...)` در `api/deps.py` برای هر درخواست زنجیره Session ← Repository ← Service را می‌سازد. در تست، `get_db` با دیتابیس موقت جایگزین می‌شود (`dependency_overrides`).
3. **DTO (Data Transfer Object)**: `schemas.py` قرارداد HTTP را از مدل دیتابیس و دامنه جدا می‌کند. مثلاً هش رمز هرگز در خروجی نمی‌آید.
4. **Service Layer**: قوانین در یک جا: حذف تگ‌های تکراری، حفظ ترتیب نویسندگان، فقط مالک می‌تواند ویرایش/حذف کند.
5. **Value Object**: `PaperQuery` پارامترهای جستجو را یک‌جا نگه می‌دارد.
6. **App Factory**: `create_app()` ساخت برنامه را قابل کنترل و تست‌پذیر می‌کند.
7. **اصول SOLID**: مسئولیت واحد (هر لایه یک کار)، وارونگی وابستگی (D)، باز برای توسعه (پیاده‌سازی جدید مخزن بدون تغییر service).
8. **12-Factor Config**: تنظیمات از متغیر محیطی/`.env` (`pydantic-settings`)، نه از داخل کد.

## ۶. پایگاه داده (SQLite + SQLAlchemy 2.0)
```mermaid
erDiagram
    USERS ||--o{ PAPERS : owns
    PAPERS ||--o{ PAPER_AUTHORS : has
    AUTHORS ||--o{ PAPER_AUTHORS : writes
    PAPERS }o--o{ TAGS : "paper_tags"
    USERS { int id PK string email UK string hashed_password }
    PAPERS { int id PK string title int year int owner_id FK datetime created_at }
    AUTHORS { int id PK string name UK }
    TAGS { int id PK string name UK }
    PAPER_AUTHORS { int paper_id PK int author_id PK int position }
```
- **نرمال‌سازی**: نویسنده و تگ جدول جدا دارند (بدون تکرار داده، قابل آمارگیری).
- **جدول رابط با `position`** برای نویسندگان، چون ترتیب نویسنده اول/دوم از نظر علمی مهم است. برای تگ‌ها ترتیب مهم نیست، پس جدول رابط ساده کافی است.
- **ایندکس** روی `email`, `title`, `year` برای سرعت جستجو/فیلتر.
- **`PRAGMA foreign_keys=ON`**: SQLite به‌صورت پیش‌فرض کلید خارجی را اعمال نمی‌کند؛ در `db/session.py` فعال شده است.
- **Alembic** (پوشه `migrations`): نسخه‌بندی ساختار دیتابیس (مثل git برای schema). دستور `alembic upgrade head` ساختار را می‌سازد. حالت `render_as_batch` چون SQLite از `ALTER` محدود پشتیبانی می‌کند.
- **آمار با SQL**: `GROUP BY` و `COUNT` در خود دیتابیس انجام می‌شود، نه با حلقه در پایتون.
- **جستجوی صفحه‌بندی‌شده**: `LIMIT/OFFSET` + شمارش کل؛ ستون‌های مرتب‌سازی از یک whitelist می‌آیند (جلوگیری از ورودی نامعتبر و SQL injection).

## ۷. امنیت
- **رمز عبور**: با `bcrypt` (الگوریتم کند و salt‌دار) هش می‌شود؛ هرگز متن ساده ذخیره نمی‌شود. bcrypt فقط ۷۲ بایت اول را می‌خواند، پس اعتبارسنجی طول در schema داریم.
- **JWT (PyJWT)**: بعد از ورود، توکن امضاشده با زمان انقضا (پیش‌فرض ۳۰ دقیقه) صادر می‌شود. کلاینت آن را در هدر `Authorization: Bearer <token>` می‌فرستد. سرور بدون جلسه (stateless) است.
- **احراز هویت در برابر مجوز**: ۴۰۱ = هویت نامشخص/نامعتبر؛ ۴۰۳ = هویت معلوم ولی مالک نیست.
- **پیام خطای ورود یکسان** («ایمیل یا رمز نادرست») تا مشخص نشود ایمیل ثبت شده یا نه.
- **اعتبارسنجی ورودی** با Pydantic و ORM پارامتری (در برابر SQL injection).
- `SECRET_KEY` از محیط خوانده می‌شود و باید در محیط واقعی تصادفی و محرمانه باشد.

## ۸. چرخه یک درخواست (مثال: `POST /api/v1/papers`)
1. Middleware شناسه درخواست (`X-Request-ID`) می‌سازد و زمان را اندازه می‌گیرد.
2. `get_current_user` توکن را اعتبارسنجی می‌کند (در غیر این صورت ۴۰۱).
3. Pydantic بدنه را اعتبارسنجی می‌کند (در غیر این صورت ۴۲۲).
4. `PaperService.create` داده را نرمال‌سازی می‌کند.
5. Repository نویسنده/تگ‌ها را get-or-create می‌کند و commit می‌کند.
6. نتیجه به DTO تبدیل و با ۲۰۱ برگردانده می‌شود؛ خطاهای دامنه توسط یک handler مرکزی به کد HTTP نگاشت می‌شوند (`main.py`).

## ۹. تست (pytest)
- **۱۸ تست، پوشش ≈ ۹۹٪.**
- **تست API** (`TestClient`) با دیتابیس in-memory جدا برای هر تست: CRUD، ۴۰۱/۴۰۳/۴۰۴/۴۰۹/۴۲۲، جستجو/مرتب‌سازی/صفحه‌بندی، آمار، حفظ ترتیب نویسندگان.
- **تست واحد سرویس** با Repository جعلی: بدون دیتابیس و HTTP.

## ۱۰. کیفیت و DevOps
- **ruff**: linter و بررسی ترتیب import.
- **GitHub Actions** (`.github/workflows/ci.yml`): با هر push، lint و تست‌ها خودکار اجرا می‌شوند.
- **Docker**: ایمیج با کاربر غیر root؛ لایه وابستگی‌ها جدا (cache)؛ قبل از اجرا migration اعمال می‌شود؛ دیتابیس روی volume.
- **requirements.txt** (اجرا) و **requirements-dev.txt** (تست و lint) با نسخه‌های ثابت جدا شده‌اند تا بازتولیدپذیر باشد.
- **لاگ** با زمان پاسخ هر درخواست.

## ۱۱. سناریوی دمو در کلاس (۵ دقیقه)
1. `uvicorn app.main:app --reload` و باز کردن `/docs`.
2. `POST /auth/register` و `POST /auth/login`؛ سپس **Authorize**.
3. ساخت یک مقاله؛ بعد تلاش بدون توکن و نشان دادن ۴۰۱.
4. جستجو: `?q=clustering&sort_by=year&order=asc&limit=2`.
5. `GET /papers/stats`.
6. ثبت‌نام کاربر دوم و تلاش برای حذف مقاله کاربر اول و نشان دادن ۴۰۳.
7. `pytest --cov=app` و نشان دادن ۱۸ تست.

## ۱۲. سوالات احتمالی استاد
- **چرا Repository؟** تا منطق کسب‌وکار به دیتابیس خاص وابسته نباشد؛ تست ساده‌تر و مهاجرت آسان‌تر.
- **چرا SQLite و کِی PostgreSQL؟** SQLite بدون سرور و عالی برای توسعه و بار کم؛ اما نوشتن هم‌زمان زیاد، چندسروره‌ای و انواع داده پیشرفته به PostgreSQL نیاز دارد. با تغییر `DATABASE_URL` و یک درایور می‌توان رفت.
- **JWT در برابر Session؟** JWT بدون حالت و مقیاس‌پذیر است، اما ابطال فوری سخت است؛ راه‌حل: عمر کوتاه + refresh token.
- **چرا sync و نه async؟** درایور SQLite همگام است؛ FastAPI توابع sync را در thread pool اجرا می‌کند. برای PostgreSQL می‌توان `asyncpg` و SQLAlchemy async را به‌کار برد.
- **مشکل N+1 را چطور حل کردید؟** با eager loading (`selectin`/`joined`) روی روابط.

## ۱۳. محدودیت‌ها و کارهای آینده (صادقانه)
- مخزن‌ها خودشان `commit` می‌کنند؛ برای تراکنش‌های چندمرحله‌ای الگوی **Unit of Work** بهتر است.
- نویسنده/تگ‌های بی‌استفاده پس از حذف مقاله پاک نمی‌شوند (نیاز به job پاک‌سازی).
- SQLite منطقه زمانی را ذخیره نمی‌کند؛ `created_at` هنگام خواندن بدون `Z` برمی‌گردد (در PostgreSQL این مشکل نیست).
- جستجو با `LIKE` است؛ برای متن بزرگ، **SQLite FTS5** یا PostgreSQL full-text.
- بدون refresh token، rate limiting، نقش‌ها (admin/user) و CORS.
- Docker و GitHub Actions نوشته شده‌اند ولی اجرای آن‌ها در محیط ساخت این پروژه آزمایش نشده است. تست‌ها، migration و سرور واقعی آزمایش شده‌اند.

## ۱۴. ایده توسعه برای پایان‌نامه/داده‌کاوی
اضافه کردن endpoint پیشنهاد مقاله مشابه با TF-IDF و cosine similarity (scikit-learn)، یا خوشه‌بندی مقالات بر اساس abstract، پشت همین سرویس.
