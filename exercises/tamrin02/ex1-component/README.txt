تمرین ۱ — مولفه‌ی نرم‌افزاری SaeInvoice (JavaScript)
======================================================
اجرا:  ex1-component/demo.html را باز کن.   تست در ترمینال:  node tests/run-node.js

مولفه چیست؟ → بخش مستقل و جایگزین‌پذیری از نرم‌افزار که فقط از طریق «رابط» با بیرون حرف می‌زند.
  رابط ارائه‌شده  (Provided) : IInvoice   → addItem، removeItem، updateQuantity، setDiscountPercent، setTaxPolicy، getSummary، clear، toJSON/fromJSON، on
  رابط موردنیاز   (Required) : ITaxPolicy → {name, calculate(amount)} — مالیات از بیرون تزریق می‌شود (Dependency Injection)

ویژگی‌های مولفه و محل آن در کد (src/invoice-component.js)
  Encapsulation  : متغیرهای items/discountPercent/taxPolicy داخل closure هستند (از بیرون دیده نمی‌شوند)
  Replaceability : setTaxPolicy() — سیاست مالیاتی را بدون تغییر مولفه عوض می‌کند (۳ پیاده‌سازی + سیاست دلخواه)
  Observer       : on('change', handler) — هر تغییر رویداد می‌فرستد
  اعتبارسنجی     : ورودی نامعتبر → InvoiceError
  فریز بودن رابط : Object.freeze — کاربر نمی‌تواند متدهای مولفه را عوض کند
  Manifest       : component.json — مشخصات مولفه (نام، نسخه، رابط‌ها، وابستگی‌ها)
  تست            : tests/tests.js — ۲۵ تست (Node و مرورگر)

سوال محتمل: «فرق مولفه با کلاس چیست؟» → مولفه واحد «استقرار و جایگزینی» با رابط مشخص و وابستگی‌های اعلام‌شده است؛
  کلاس واحد «کدنویسی» است. این مولفه با یک فایل و یک Manifest در هر پروژه‌ای قابل استفاده است.
