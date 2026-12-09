تمرین ۲ — مولفه‌ی نرم‌افزاری مطابق مدل استاندارد COM / DCOM
============================================================
دو شکل از یک مولفه (Sae.InvoiceCalculator با رابط‌های IInvoiceCalculator و IPersistState):

۱) COM واقعی (ویندوز) ← پوشه‌ی windows-com
   InvoiceCalculator.cs (C#) ، build.bat ، register.bat ، test.vbs ، test-dcom.vbs ، README.txt
   دانلود یکجا: downloads/SaeInvoice-COM-windows.zip

۲) شبیه‌ساز COM/DCOM (JavaScript) ← simulator/com-model.js + index.html + demo.js
   چون هاست لینوکسی COM ندارد، قواعد COM (IUnknown، RefCount، QueryInterface، CLSID/ProgID، Class Factory،
   Registry، HRESULT) و DCOM (Proxy / Stub / Marshaling) در مرورگر شبیه‌سازی شده تا همین‌جا قابل نمایش باشد.
   تست:  node simulator/test-node.js   (۲۳ تست)

سوال‌های محتمل
  • COM چیست؟ استاندارد باینریِ مستقل از زبان برای ساخت و استفاده از مولفه‌ها از طریق رابط‌های GUID‌دار.
  • چرا QueryInterface؟ برای پرسیدن «آیا این رابط را داری؟» بدون دانستن کلاس شیء؛ اگر نداشت E_NOINTERFACE.
  • RefCount چیست؟ هر کلاینت یک مرجع نگه می‌دارد (AddRef)؛ با Release آزاد می‌کند؛ در صفر شدن شیء نابود می‌شود.
  • فرق DCOM با COM؟ همان مدل ولی شیء روی ماشین دیگر است؛ Proxy در کلاینت و Stub در سرور با Marshaling و RPC.
