تمرین ۳ — برنامه‌ی سرویس‌گرا با دو سرویس مستقل (PHP + Python)
==================================================================
اجرا روی هاست: ex3-soa/index.html را باز کن.

سرویس ۱ (PHP)     service-php/index.php        هزینه‌ی ارسال     ?op=quote&city=ساری&weight=2.5
سرویس ۲ (Python)  service-python/pricing.py    تخفیف و مالیات    ?op=quote&amount=5000000&coupon=SAE10
مصرف‌کننده        index.html + app.js + orchestrator.js  (هر دو را موازی صدا می‌زند و نتیجه را ترکیب می‌کند)

راه‌اندازی سرویس Python روی cPanel
  ۱) پوشه‌ی service-python آپلود شود.
  ۲) روی pricing.py مجوز 755 بده (File Manager ← Permissions).
  ۳) .htaccess همان پوشه CGI را فعال می‌کند. اگر خطای 500 دیدی، خط «Options +ExecCGI» را از آن حذف کن.
  ۴) اگر هاستت CGI ندارد: بخش «Setup Python App» در cPanel، یا فقط روی کامپیوتر خودت:
        python3 service-python/pricing.py --serve 8001
     و در صفحه‌ی index.html آدرس سرویس Python را بگذار:  http://localhost:8001/

تست‌ها
  python3 service-python/test_pricing.py   ← ۱۷ تست (منطق + اجرای CGI واقعی)
  node test-orchestrator.js                ← ۷ تست هماهنگ‌کننده (با fetch ساختگی)

نکات برای توضیح به استاد
  • استقلال: دو سرویس، دو زبان، دو پوشه؛ هیچ‌کدام از دیگری خبر ندارد. «شبیه‌سازی خرابی» را بزن.
  • قرارداد: ورودی query و خروجی JSON با قالب یکسان {ok, service, language, data|error}؛ op=describe توصیف سرویس.
  • ترکیب: buildOrder در orchestrator.js خروجی دو سرویس را به سفارش واحد تبدیل می‌کند.
  • فرق با تمرین‌های قبل: اینجا «چندزبانه بودن» سرویس‌ها نشان داده شده؛ مصرف‌کننده فقط HTTP+JSON می‌بیند.
