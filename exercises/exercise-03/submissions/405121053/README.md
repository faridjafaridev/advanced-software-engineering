# PassGuard

- **نام و نام خانوادگی:** پرهام نظری پورکیائی
- **شماره‌ی دانشجویی:** 405121053
- **زبان برنامه‌نویسی:** Python نسخه‌ی 3.10 یا بالاتر

مؤلفه‌ی نرم‌افزاری سنجش قدرت رمز عبور، به زبان Python که از طریق مدل استاندارد **COM** هم قابل استفاده است. هسته‌ی مؤلفه کتابخانه‌ی خارجی ندارد و لایه‌ی COM از `pywin32` استفاده می‌کند (فقط ویندوز).

## ساختار پروژه

مسیرهای زیر داخل پوشه‌ی `PassGuard` هستند.

| مسیر | کار |
|---|---|
| `passguard/__init__.py` | تعریف بخش‌های عمومی مؤلفه |
| `passguard/rules.py` | قوانین رمز و تأمین‌کننده‌ی قوانین |
| `passguard/validator.py` | محاسبه‌ی امتیاز و سطح قدرت |
| `com_server.py` | ثبت و ارائه‌ی مؤلفه به‌صورت سرور COM |
| `com_client.py` | نمونه‌ی مشتری COM |
| `demo.py` | نمونه‌ی استفاده |
| `tests/` | تست‌ها |

## رابط‌های مؤلفه

- **رابط ارائه‌شده:** `validate`، `calculate_score`، `determine_level`
- **رابط مورد نیاز:** `RuleProvider`، که قوانین را به مؤلفه می‌دهد
- **گسترش:** هر قانون جدید از `PasswordRule` ارث می‌برد

## اجرای قدم‌به‌قدم

۱. Python نسخه‌ی 3.10 یا بالاتر را نصب کنید و نسخه را بررسی کنید:

    python --version

۲. پوشه‌ی پروژه را در PowerShell باز کنید:

    cd PassGuard

۳. نمونه را اجرا کنید:

    python demo.py

خروجی:

    Ab1! 39 weak ['At least 8 characters']
    Password1! 69 medium ['Not a common password']
    Blue-Tiger-42x 90 strong []

۴. تست‌ها را اجرا کنید (هر ۵ تست باید OK شوند):

    python -m unittest discover -s tests -t .

## استفاده در کد

    from passguard import validate

    result = validate("Blue-Tiger-42x")
    print(result.score, result.level.value, result.problems)

## اجرا به‌صورت مؤلفه‌ی COM (ویندوز)

- **ProgID:** `PassGuard.Validator`
- **نوع:** سرور خارج از پردازه (LocalServer)
- **رابط:** `IDispatch` با متدهای `Score(password)`، `Level(password)` و `Problems(password)`

۱. نصب پیش‌نیاز (داخل پوشه‌ی `PassGuard`):

    pip install -r requirements.txt

۲. ثبت مؤلفه در PowerShell با دسترسی Administrator:

    python com_server.py --register

۳. اجرای مشتری Python:

    python com_client.py

۴. استفاده از همان مؤلفه در PowerShell، بدون کد Python در سمت مشتری:

    $guard = New-Object -ComObject PassGuard.Validator
    $guard.Score("Blue-Tiger-42x")
    $guard.Level("Blue-Tiger-42x")

۵. حذف ثبت مؤلفه:

    python com_server.py --unregister

## امتیازدهی

- طول: حداکثر ۵۰ امتیاز (۸، ۱۲ و ۱۶ کاراکتر)
- تنوع کاراکتر: حداکثر ۵۰ امتیاز
- رمز کوتاه‌تر از ۴ کاراکتر: صفر
- رمز کوتاه‌تر از ۸ کاراکتر: حداکثر ۳۹
- رد شدن حتی یک قانون: حداکثر ۶۹
- سطح‌ها: زیر ۴۰ ضعیف، ۴۰ تا ۶۹ متوسط، ۷۰ به بالا قوی

## محدودیت‌ها

- فهرست رمزهای رایج کوتاه و نمونه است.
- فاصله هم به‌عنوان symbol حساب می‌شود.
