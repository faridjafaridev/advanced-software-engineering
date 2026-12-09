نام و نام خانوادگی: سید علی ابراهیمی

شماره‌ی دانشجویی: 405119263



تمرین‌های هفته — مهندسی نرم‌افزار پیشرفته (سه تمرین در یک بسته)

==============================================================

راه‌اندازی روی cPanel

&#x20; ۱) یک ساب‌دامین بساز (مثلاً ex.sae22.ir) و zip را در Document Root آن آپلود و Extract کن.

&#x20; ۲) https://ex.sae22.ir را باز کن؛ صفحه‌ی اصلی لینک سه تمرین را دارد.

&#x20; ۳) فقط برای سرویس Python (تمرین ۳): روی ex3-soa/service-python/pricing.py مجوز 755 بده.

&#x20;    اگر خطای 500 دیدی، در ex3-soa/service-python/.htaccess خط «Options +ExecCGI» را حذف کن.

&#x20;    اگر هاست CGI نداشت: python3 pricing.py --serve 8001 روی کامپیوتر خودت و تغییر آدرس در صفحه‌ی تمرین ۳.



محتوا

&#x20; index.html                صفحه‌ی اصلی (ورودی سه تمرین)

&#x20; assets/                   استایل و جاوااسکریپت مشترک همه‌ی صفحات

&#x20; ex1-component/            تمرین ۱: مولفه‌ی JavaScript (SaeInvoice) + تست + demo

&#x20; ex2-com/                  تمرین ۲: COM واقعی با C# (windows-com/) + شبیه‌ساز COM/DCOM (simulator/) + demo

&#x20; ex3-soa/                  تمرین ۳: سرویس PHP + سرویس Python + مصرف‌کننده/هماهنگ‌کننده

&#x20; هر پوشه README.txt جدا دارد (توضیح و نکات ارائه).



تست‌های خودکار (اجرا روی کامپیوتر دارای Node و Python)

&#x20; node ex1-component/tests/run-node.js           ← ۲۵ تست

&#x20; node ex2-com/simulator/test-node.js            ← ۲۳ تست

&#x20; python3 ex3-soa/service-python/test\_pricing.py ← ۱۷ تست

&#x20; node ex3-soa/test-orchestrator.js              ← ۷ تست



نکته‌ی صداقت برای ارائه

&#x20; • تمرین ۲: COM واقعی فقط روی ویندوز اجرا می‌شود (کد کامل و فایل‌های build/register/test داخل ex2-com/windows-com و zip دانلودی هست).

&#x20;   صفحه‌ی وب، شبیه‌ساز همان قواعد COM/DCOM است و در متن صفحه هم به‌عنوان «شبیه‌ساز» معرفی شده.



