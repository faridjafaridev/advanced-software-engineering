ShortLink — سرویس کوتاه‌کننده‌ی نشانی با API عمومی و مستندات کامل
==================================================================
تمرین مستقل درس مهندسی نرم‌افزار پیشرفته
دانشجو: سید علی ابراهیمی    استاد: مجید ابوطالبی    دانشگاه آزاد اسلامی واحد ساری

راه‌اندازی (cPanel)
  ۱) یک ساب‌دامین بسازید (مثلاً link.sae22.ir) و Document Root آن را ببینید.
  ۲) زیپ را همان‌جا آپلود و Extract کنید. باید index.html ، api/ ، assets/ ، docs/ ، data/ ، redirect.php و .htaccess
     مستقیم داخل Document Root باشند (نه داخل یک پوشه‌ی اضافه).
  ۳) سایت را باز کنید؛ سپس  /api/tests.php  (تست واحد)  و  /docs/tests.html  (تست قرارداد API) را اجرا کنید.
  PHP 7.2 یا بالاتر و mod_rewrite لازم است؛ پوشه‌ی data باید قابل نوشتن باشد.
  عیب‌یابی کامل: docs/deployment.html

محتوا
  index.html stats.html developers.html   رابط وب (ساده؛ مشتری همین API)
  api/v1/index.php                        API (REST)         api/v1/openapi.json  قرارداد OpenAPI
  api/lib/*.php                           هسته: http ، auth ، ratelimit ، links ، storage
  redirect.php                            لینک کوتاه  /s/{code}
  assets/linkshort-sdk.js                 کتابخانه‌ی کلاینت (برای UI و برای دیگران)
  docs/                                   مستندات (HTML + منبع Markdown + نمودارها)
      srs ، design ، api (تعاملی) ، developer-guide ، test-plan ، deployment ، policies ، user-guide ، explain
  tests/                                  contract.js (۲۷ تست) و run-node.js
  tools/                                  make_openapi.py ، build_docs.js

تست از ترمینال (Node 18+):   node tests/run-node.js https://دامنه
ابتدا docs/index.html و docs/explain.html را بخوانید.
