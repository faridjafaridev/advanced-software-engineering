# AuthService: مؤلفه احراز هویت کاربر در PHP

پیاده‌سازی یک مؤلفه نرم‌افزاری (Component) برای **ثبت‌نام، ورود و تغییر رمز عبور** با زبان PHP.
این پروژه برای تمرین درس مهندسی نرم‌افزار (فصل ۱۷ کتاب سامرویل: مهندسی نرم‌افزار مبتنی بر مؤلفه، CBSE) نوشته شده است.

| مشخصات            | مقدار            |
| ----------------- | ---------------- |
| ارائه‌دهنده       | مهرداد تقی‌زاده  |
| شماره دانشجویی    | 405119213        |
| استاد             | مجید ابوطالبی    |
| درس               | مهندسی نرم‌افزار |
| زبان برنامه‌نویسی | PHP              |
| تاریخ             | آذر ۱۴۰۵         |

## ویژگی‌ها

- ثبت‌نام کاربر جدید (با اعتبارسنجی نام کاربری و حداقل طول رمز ۶ کاراکتر)
- ورود با نام کاربری و رمز عبور
- تغییر رمز عبور (با تأیید رمز فعلی)
- ذخیره فقط **هش** رمز عبور، نه خود رمز
- الگوریتم هش و محل ذخیره کاربران **قابل تعویض** هستند، بدون تغییر در کد مؤلفه

## ساختار پروژه

| فایل                          | نقش                                                                                      |
| ----------------------------- | ---------------------------------------------------------------------------------------- |
| `AuthInterface.php`           | رابط ارائه‌شده (Provides Interface): `register`, `login`, `changePassword`, `userExists` |
| `PasswordHasherInterface.php` | رابط موردنیاز اول (Requires Interface): `hash`, `verify`                                 |
| `UserRepositoryInterface.php` | رابط موردنیاز دوم (Requires Interface): `save`, `findHash`, `exists`                     |
| `Hashers.php`                 | پیاده‌سازی‌های هش: `BcryptHasher` و `Sha256Hasher`                                       |
| `Repositories.php`            | پیاده‌سازی‌های ذخیره‌سازی: `InMemoryUserRepository` و `JsonFileUserRepository`           |
| `AuthService.php`             | خود مؤلفه که `AuthInterface` را پیاده می‌کند و دو رابط موردنیاز را مصرف می‌کند           |
| `index.php`                   | برنامه نمونه مصرف‌کننده که استفاده و جایگزینی را نشان می‌دهد                             |

## معماری

```
        Consumer App (index.php)
                  |
                  |  Provides Interface (AuthInterface)
                  v
        +-------------------------+
        |       AuthService       |   <-- Component
        |     (private data)      |
        +-------------------------+
            |                 |
            | Requires        | Requires
            v                 v
 PasswordHasherInterface   UserRepositoryInterface
     |            |            |              |
 BcryptHasher Sha256Hasher InMemory...   JsonFile...
```

مؤلفه فقط به **رابط‌ها** وابسته است و وابستگی‌ها از طریق سازنده تزریق می‌شوند (Dependency Injection).

## پیش‌نیاز

- PHP نسخه ۷.۴ یا بالاتر (در کد از property typing استفاده شده است)

## نحوه اجرا

هر ۷ فایل را در یک پوشه قرار بده و اجرا کن:

```bash
php index.php
```

### خروجی مورد انتظار

```
ورود با رمز درست: موفق
ورود با رمز غلط: ناموفق
ورود علی: موفق
خطا: رمز عبور باید حداقل ۶ کاراکتر باشد
ورود با رمز جدید: موفق
```

پس از اجرا فایل `users.json` ساخته می‌شود. محتوای آن به شکل «نام کاربری: نمک:هش» است و رمز اصلی هیچ‌جا ذخیره نمی‌شود.

## نمونه استفاده

```php
require_once 'AuthService.php';
require_once 'Hashers.php';
require_once 'Repositories.php';

// bcrypt + ذخیره در حافظه
$auth = new AuthService(new BcryptHasher(), new InMemoryUserRepository());

// یا همان مؤلفه با SHA-256 + ذخیره در فایل JSON
$auth2 = new AuthService(new Sha256Hasher(), new JsonFileUserRepository(__DIR__ . '/users.json'));

$auth->register('arezoo', '123456');
$auth->login('arezoo', '123456');                       // true
$auth->changePassword('arezoo', '123456', 'newpass77');
```

## خطاها

| متد                           | شرط                           | استثنا                     |
| ----------------------------- | ----------------------------- | -------------------------- |
| `register`                    | نام کاربری خالی               | `InvalidArgumentException` |
| `register` / `changePassword` | رمز کوتاه‌تر از ۶ کاراکتر     | `InvalidArgumentException` |
| `register`                    | نام کاربری تکراری             | `RuntimeException`         |
| `changePassword`              | نام کاربری یا رمز فعلی نادرست | `RuntimeException`         |

متد `login` استثنا نمی‌اندازد و فقط `true` یا `false` برمی‌گرداند.

## توسعه: افزودن ذخیره‌سازی در پایگاه داده

برای استفاده از MySQL (یا هر پایگاه داده دیگر) کافی است یک کلاس جدید بنویسی و هنگام ساخت مؤلفه به آن بدهی:

```php
class PdoUserRepository implements UserRepositoryInterface
{
    public function __construct(private PDO $pdo) {}

    public function save(string $username, string $hash): void
    {
        $st = $this->pdo->prepare("REPLACE INTO users (username, password_hash) VALUES (?, ?)");
        $st->execute([$username, $hash]);
    }

    public function findHash(string $username): ?string
    {
        $st = $this->pdo->prepare("SELECT password_hash FROM users WHERE username = ?");
        $st->execute([$username]);
        return $st->fetchColumn() ?: null;
    }

    public function exists(string $username): bool
    {
        return $this->findHash($username) !== null;
    }
}
```

همین‌طور برای هش جدید (مثلاً Argon2) فقط کافی است `PasswordHasherInterface` را پیاده‌سازی کنی. کد `AuthService` تغییر نمی‌کند.

## نکته امنیتی

`Sha256Hasher` فقط برای نشان‌دادن قابلیت جایگزینی نوشته شده است. در پروژه واقعی از `BcryptHasher` (یا Argon2) استفاده کن.

## تطبیق با اصول فصل ۱۷ سامرویل

| اصل CBSE        | تحقق در پروژه                                           |
| --------------- | ------------------------------------------------------- |
| استقلال         | `AuthService` فقط به دو رابط وابسته است                 |
| کپسوله‌سازی     | `$hasher`، `$repository` و `validatePassword` خصوصی‌اند |
| رابط ارائه‌شده  | `AuthInterface`                                         |
| رابط موردنیاز   | `PasswordHasherInterface` و `UserRepositoryInterface`   |
| قابلیت جایگزینی | تعویض هشر و مخزن بدون تغییر در مؤلفه                    |
| استفاده مجدد    | قابل استفاده در هر پروژه وب PHP                         |
