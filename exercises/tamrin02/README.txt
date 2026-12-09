تمرین‌های هفته — مهندسی نرم‌افزار پیشرفته (سه تمرین در یک بسته)
==============================================================
راه‌اندازی روی cPanel
  ۱) یک ساب‌دامین بساز (مثلاً ex.sae22.ir) و zip را در Document Root آن آپلود و Extract کن.
  ۲) https://ex.sae22.ir را باز کن؛ صفحه‌ی اصلی لینک سه تمرین را دارد.
  ۳) فقط برای سرویس Python (تمرین ۳): روی ex3-soa/service-python/pricing.py مجوز 755 بده.
     اگر خطای 500 دیدی، در ex3-soa/service-python/.htaccess خط «Options +ExecCGI» را حذف کن.
     اگر هاست CGI نداشت: python3 pricing.py --serve 8001 روی کامپیوتر خودت و تغییر آدرس در صفحه‌ی تمرین ۳.

محتوا
  index.html                صفحه‌ی اصلی (ورودی سه تمرین)
  assets/                   استایل و جاوااسکریپت مشترک همه‌ی صفحات
  ex1-component/            تمرین ۱: مولفه‌ی JavaScript (SaeInvoice) + تست + demo
  ex2-com/                  تمرین ۲: COM واقعی با C# (windows-com/) + شبیه‌ساز COM/DCOM (simulator/) + demo
  ex3-soa/                  تمرین ۳: سرویس PHP + سرویس Python + مصرف‌کننده/هماهنگ‌کننده
  هر پوشه README.txt جدا دارد (توضیح و نکات ارائه).

تست‌های خودکار (اجرا روی کامپیوتر دارای Node و Python)
  node ex1-component/tests/run-node.js           ← ۲۵ تست
  node ex2-com/simulator/test-node.js            ← ۲۳ تست
  python3 ex3-soa/service-python/test_pricing.py ← ۱۷ تست
  node ex3-soa/test-orchestrator.js              ← ۷ تست

نکته‌ی صداقت برای ارائه
  • تمرین ۲: COM واقعی فقط روی ویندوز اجرا می‌شود (کد کامل و فایل‌های build/register/test داخل ex2-com/windows-com و zip دانلودی هست).
    صفحه‌ی وب، شبیه‌ساز همان قواعد COM/DCOM است و در متن صفحه هم به‌عنوان «شبیه‌ساز» معرفی شده.
