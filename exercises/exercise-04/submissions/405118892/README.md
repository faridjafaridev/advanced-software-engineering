<div dir="rtl">

# مؤلفهٔ سبد خرید با COM، DCOM و COM+

تمرین درس **مهندسی نرم‌افزار** (فصل ۱۷ کتاب سامرویل – مهندسی نرم‌افزار مبتنی بر مؤلفه)

| مشخصات         | توضیحات          |
| -------------- | ---------------- |
| ارائه‌دهنده    | آرزو مسافر       |
| شماره دانشجویی | 405118892        |
| استاد          | مجید ابوطالبی    |
| درس            | مهندسی نرم‌افزار |
| زمان           | آذر ۱۴۰۵         |

---

## معرفی

در تمرین قبل، مؤلفهٔ «سبد خرید» با PHP و رابط‌های (Interface) زبان ساخته شد. در این پروژه همان ایده با فناوری‌های مؤلفه‌ای مایکروسافت پیاده‌سازی شده است:

- **COM:** مؤلفهٔ دودویی مستقل از زبان که با ProgID و از طریق رجیستری ویندوز پیدا می‌شود.
- **DCOM:** فراخوانی همان مؤلفه از رایانهٔ دیگر روی شبکه (شفافیت موقعیت).
- **COM+:** افزودن سرویس‌های زمان اجرا مثل Object Pooling، Transaction، امنیت و اجرای جداگانه، بدون تغییر در منطق مؤلفه.

مؤلفه با **C# (.NET)** نوشته شده و مشتری‌ها با **VBScript** و **PHP** هستند تا استقلال از زبان نشان داده شود.

## ساختار پروژه

```text
.
├── CartCom.cs               # مؤلفه: ICart, IDiscount, Cart, NoDiscount, PercentDiscount
├── CartServiced.cs          # نسخهٔ COM+ (ServicedCart)
├── AssemblyInfo.cs          # شناسهٔ Type Library و تنظیمات COM+
├── build_and_register.bat   # کامپایل و ثبت (regasm و regsvcs)
├── client.vbs               # مشتری VBScript (محلی)
├── client.php               # مشتری PHP (محلی)
└── client_dcom.php          # مشتری PHP (راه دور با DCOM)
```

| فایل                        | نقش                                                                                                  |
| --------------------------- | ---------------------------------------------------------------------------------------------------- |
| `CartCom.cs`                | رابط ارائه‌شده `ICart`، رابط موردنیاز `IDiscount` و کلاس‌های `Cart`، `NoDiscount`، `PercentDiscount` |
| `CartServiced.cs`           | `ServicedCart`: همان سبد با Pooling و Transaction                                                    |
| `AssemblyInfo.cs`           | GUID اسمبلی، نام برنامهٔ COM+ و نوع فعال‌سازی (Server)                                               |
| `build_and_register.bat`    | ساخت کلید، کامپایل و ثبت در رجیستری و Component Services                                             |
| `client.vbs` / `client.php` | مشتری‌های COM محلی                                                                                   |
| `client_dcom.php`           | مشتری DCOM                                                                                           |

## معماری

```text
  مشتری (PHP / VBScript / ...)
          │  ProgID: ShoppingCartCom.Cart
          ▼
     رجیستری ویندوز  ──►  ShoppingCartCom.dll
          │
          ▼
   ┌───────────────┐   نیاز دارد به   ┌─────────────────────┐
   │   Cart        │ ───────────────► │ IDiscount (Requires)│
   │ (ICart)       │                  └──────────┬──────────┘
   └───────────────┘                  NoDiscount / PercentDiscount
```

## شناسه‌های COM

| نوع         | نام               | ProgID                            |
| ----------- | ----------------- | --------------------------------- |
| کلاس        | `Cart`            | `ShoppingCartCom.Cart`            |
| کلاس        | `NoDiscount`      | `ShoppingCartCom.NoDiscount`      |
| کلاس        | `PercentDiscount` | `ShoppingCartCom.PercentDiscount` |
| کلاس (COM+) | `ServicedCart`    | `ShoppingCartCom.ServicedCart`    |

رابط‌ها (`ICart`, `IDiscount`, `IPercentDiscount`) از نوع **Dual** هستند؛ یعنی هم با vtable (مثل C++) و هم با IDispatch (مثل VBScript و PHP) قابل استفاده‌اند.

## پیش‌نیازها

- ویندوز
- .NET Framework (به‌همراه ابزارهای `csc`، `sn`، `regasm` و `regsvcs`)
- **Developer Command Prompt** با دسترسی **Administrator**
- برای مشتری PHP: فعال بودن `extension=com_dotnet` در `php.ini`
- برای DCOM: فعال بودن `com.allow_dcom = true` در `php.ini` مشتری

## ساخت و ثبت

فایل `build_and_register.bat` را با دسترسی Administrator اجرا کنید. مراحل آن:

```bat
sn -k ShoppingCart.snk
csc /target:library /out:ShoppingCartCom.dll /keyfile:ShoppingCart.snk /r:System.EnterpriseServices.dll AssemblyInfo.cs CartCom.cs CartServiced.cs
%windir%\Microsoft.NET\Framework64\v4.0.30319\regasm.exe ShoppingCartCom.dll /codebase /tlb:ShoppingCartCom.tlb
%windir%\Microsoft.NET\Framework64\v4.0.30319\regsvcs.exe ShoppingCartCom.dll
```

| دستور              | کار                                                         |
| ------------------ | ----------------------------------------------------------- |
| `sn -k`            | ساخت کلید امضای قوی (لازم برای COM+)                        |
| `csc`              | کامپایل به DLL                                              |
| `regasm /codebase` | ثبت CLSID و ProgID در رجیستری (COM و پایهٔ DCOM)            |
| `regsvcs`          | ساخت برنامهٔ `ShoppingCartApp` در Component Services (COM+) |

> اگر PHP یا مشتری ۳۲ بیتی است، به‌جای `Framework64` از پوشهٔ `Framework` استفاده کنید.

## نحوهٔ اجرا

### ۱) COM محلی با VBScript

```bash
cscript client.vbs
```

```vb
Set cart = CreateObject("ShoppingCartCom.Cart")
cart.AddItem "Book", 100000, 2
cart.AddItem "Pen", 5000, 4
WScript.Echo cart.GetTotal()      ' 220000

Set disc = CreateObject("ShoppingCartCom.PercentDiscount")
disc.Percent = 10
cart.SetDiscount disc
WScript.Echo cart.GetTotal()      ' 198000
```

### ۲) COM محلی با PHP

```bash
php client.php
```

خروجی مورد انتظار:

```text
Total (no discount): 220000
Total (10% discount): 198000
COM error: ...
```

خط آخر عمداً خطای اعتبارسنجی است (`AddItem("Bad", -5, 1)`) و نشان می‌دهد استثنای C# در PHP به `com_exception` تبدیل می‌شود.

### ۳) DCOM (از رایانهٔ دیگر)

۱. مؤلفه را روی **رایانهٔ سرور** با `regasm` ثبت کنید.
۲. در `client_dcom.php` مقدار `$server` را به نام یا آدرس سرور تغییر دهید.
۳. اجرا:

```bash
php client_dcom.php
```

```php
$cart = new COM("ShoppingCartCom.Cart", $server);   // تنها تفاوت: آرگومان دوم
```

روی سرور:

- با `dcomcnfg` برای کلاس مؤلفه، مجوز **Launch and Activation** و **Access** را به کاربر مشتری بدهید.
- فایروال باید ترافیک DCOM را مجاز کند (پورت ۱۳۵ و بازهٔ پورت‌های RPC).

### ۴) COM+

برای استفاده از نسخهٔ مدیریت‌شده فقط ProgID را عوض کنید؛ کد مشتری تغییر نمی‌کند:

```php
$cart = new COM("ShoppingCartCom.ServicedCart");
```

سپس در ابزار **Component Services** (یا `dcomcnfg`) برنامهٔ `ShoppingCartApp` را برای تنظیم Pooling، Security و Transaction ببینید.

## رابط عمومی مؤلفه (`ICart`)

| متد                              | توضیح                                                 |
| -------------------------------- | ----------------------------------------------------- |
| `AddItem(name, price, quantity)` | افزودن کالا (قیمت منفی یا تعداد کمتر از ۱ خطا می‌دهد) |
| `RemoveItem(name)`               | حذف کالا بر اساس نام                                  |
| `GetTotal()`                     | مبلغ نهایی پس از اعمال تخفیف                          |
| `GetItemCount()`                 | تعداد ردیف‌های سبد                                    |
| `Clear()`                        | خالی‌کردن سبد                                         |
| `SetDiscount(IDiscount)`         | تزریق تخفیف‌دهنده (پیش‌فرض: `NoDiscount`)             |

## ویژگی‌های COM+ در `ServicedCart`

| ویژگی                           | توضیح                                                                                 |
| ------------------------------- | ------------------------------------------------------------------------------------- |
| `[ObjectPooling]`               | حداقل ۲ و حداکثر ۱۰ شیء آماده در استخر                                                |
| `Deactivate()`                  | هنگام بازگشت به استخر، سبد پاک و تخفیف به `NoDiscount` برمی‌گردد تا داده‌ها نشت نکنند |
| `[Transaction(Supported)]`      | اگر مشتری داخل تراکنش باشد، مؤلفه هم وارد آن می‌شود                                   |
| `ApplicationActivation(Server)` | اجرا در فرایند جدا (`dllhost.exe`)؛ خرابی مؤلفه مشتری را از بین نمی‌برد               |

## مقایسهٔ COM، DCOM و COM+

| ویژگی          | COM                         | DCOM                  | COM+                           |
| -------------- | --------------------------- | --------------------- | ------------------------------ |
| محل اجرا       | همان رایانه                 | رایانهٔ دیگر روی شبکه | همان رایانه یا راه دور         |
| هدف            | مؤلفهٔ دودویی مستقل از زبان | توزیع مؤلفه روی شبکه  | مدیریت، مقیاس و امنیت          |
| سرویس اضافه    | ندارد                       | Marshaling شبکه‌ای    | Pooling، Transaction، Security |
| ابزار          | `regasm` / `regsvr32`       | `dcomcnfg`            | Component Services             |
| تغییر کد مشتری | –                           | فقط افزودن نام سرور   | تقریباً هیچ                    |

## تطبیق با اصول فصل ۱۷ سامرویل

| اصل CBSE         | در این پروژه                                        |
| ---------------- | --------------------------------------------------- |
| رابط ارائه‌شده   | `ICart`                                             |
| رابط موردنیاز    | `IDiscount`                                         |
| استقلال از زبان  | مؤلفه C# است و با VBScript و PHP صدا زده می‌شود     |
| کپسوله‌سازی      | داده‌ها `private` و فقط با رابط در دسترس‌اند        |
| جایگزینی         | تعویض `NoDiscount` و `PercentDiscount` در زمان اجرا |
| استفادهٔ مجدد    | یک DLL برای همهٔ مشتری‌های سیستم                    |
| استقرار و مدیریت | رجیستری، COM+ و `dcomcnfg`                          |
| توزیع‌پذیری      | DCOM                                                |

## محدودیت‌ها

- فقط روی **ویندوز** اجرا می‌شود.
- ثبت و پیکربندی (رجیستری، مجوزهای DCOM، فایروال) پیچیده است.
- برای ثبت و اجرای COM+ به دسترسی Administrator نیاز است.

</div>
