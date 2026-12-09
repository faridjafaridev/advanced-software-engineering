نام و نام خانوادگی: مهدی یدی
شماره‌ی دانشجویی: 405758484
زبان برنامه‌نویسی و نسخه: C# (.NET 11.0 Windows COM Interop) + PowerShell / Python 3
روش اجرای برنامه:
در این تمرین یک مولفه استاندارد COM با شناسه‌های یکتای GUID (CLSID) و ProgID با نام UniversityLab.CurrencyConverter ساخته شده است که در رجیستری ویندوز ثبت می‌شود و از زبان‌های دیگر فراخوانی می‌گردد.

مراحل اجرا:
1. وارد پوشه سرور COM شوید و پروژه را بیلد کنید:
   cd CurrencyComServer
   dotnet build
2. ترمینال (CMD یا PowerShell) را به صورت Run as Administrator باز کرده و فایل COM تولیدشده را ثبت کنید:
   regsvr32 bin\Debug\net8.0-windows\CurrencyComServer.comhost.dll
3. کلاینت PowerShell را اجرا کنید:
   powershell -ExecutionPolicy Bypass -File ..\Clients\client.ps1
   (یا با پایتون پس از نصب pywin32 فایل client.py را اجرا کنید)
4. برای حذف مؤلفه از رجیستری ویندوز پس از تست:
   regsvr32 /u bin\Debug\net8.0-windows\CurrencyComServer.comhost.dll