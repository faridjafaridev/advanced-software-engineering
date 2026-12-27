# CompuFlow

سرویس مدیریت مؤلفه‌ها و موجودی توزیع‌شده: ثبت مؤلفه‌های نرم‌افزاری و سخت‌افزاری، مدیریت موجودی، ثبت گره‌ها و ثبت رویدادها (Audit)

- **نام و نام خانوادگی:** پرهام نظری پورکیائی
- **شماره‌ی دانشجویی:** 405121053
- **درس:** مهندسی نرم‌افزار پیشرفته
- **زبان برنامه‌نویسی و نسخه:** Python 3.11 یا بالاتر
- **ابزارها:** FastAPI، Pydantic، SQLAlchemy، SQLite

## روش اجرای برنامه

دستورها برای PowerShell در ویندوز هستند:

```powershell
cd CompuFlow
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn compuflow_service.main:app --app-dir src
```

مستندات API در `http://127.0.0.1:8000/docs` و وضعیت سرویس در `http://127.0.0.1:8000/api/v1/health` در دسترس است.

## اجرای تست‌ها

```powershell
.\.venv\Scripts\python.exe -m pytest
```

## معماری

| لایه | مسیر | کار |
|---|---|---|
| API | `src/compuflow_service/api` | دریافت درخواست‌ها |
| Application | `src/compuflow_service/application` | منطق برنامه |
| Domain | `src/compuflow_service/domain` | موجودیت‌ها |
| Infrastructure | `src/compuflow_service/infrastructure` | دسترسی به داده |
| Contracts | `src/compuflow_service/contracts` | DTOها و رابط‌ها |

## مسیرهای اصلی API

| مسیر | کار |
|---|---|
| `/api/v1/components` | ثبت، جستجو و ویرایش مؤلفه‌ها |
| `/api/v1/inventory` | مدیریت موجودی |
| `/api/v1/nodes` | ثبت و پایش گره‌ها |
| `/api/v1/health` | سلامت سرویس |

## تنظیمات

همه‌ی تنظیمات مقدار پیش‌فرض دارند و برای اجرای محلی به فایل `.env` نیازی نیست. متغیرها پیشوند `COMPUFLOW_` دارند. پایگاه داده در `data/compuflow.db` ساخته می‌شود.
