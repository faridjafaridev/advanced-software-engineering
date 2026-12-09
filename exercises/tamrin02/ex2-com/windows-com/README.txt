مولفه‌ی واقعی COM (ویندوز) — Sae.InvoiceCalculator
=====================================================
پیش‌نیاز: ویندوز ۱۰ یا ۱۱ (یا سرور) — .NET Framework 4 که خودش در ویندوز هست. چیز اضافه‌ای نصب نمی‌شود.

مراحل
  ۱) build.bat را اجرا کن            ← SaeInvoice.dll ساخته می‌شود
  ۲) register.bat را «Run as administrator» اجرا کن   ← کلاس در رجیستری ویندوز ثبت می‌شود (regasm)
  ۳) در Command Prompt:   cscript //nologo test.vbs   ← کلاینت COM مولفه را می‌سازد و صدا می‌زند
  ۴) پایان کار (اختیاری): unregister.bat

چه اتفاقی افتاد؟ (برای توضیح به استاد)
  • [Guid] روی رابط‌ها = IID ، روی کلاس = CLSID ؛ [ProgId] = "Sae.InvoiceCalculator"
  • regasm در HKCR ثبت می‌کند:  ProgId → CLSID → InprocServer32 (mscoree.dll + نام اسمبلی)
  • CreateObject("Sae.InvoiceCalculator"): ProgID را به CLSID تبدیل می‌کند، Class Factory شیء را می‌سازد (RefCount=1)
  • IUnknown (QueryInterface/AddRef/Release) را CLR خودکار می‌دهد؛ چون کلاس دو رابط را پیاده کرده، QueryInterface برای هر دو موفق است
  • Set calc = Nothing یعنی Release؛ با RefCount صفر شیء آزاد می‌شود
  • ورودی نامعتبر → ArgumentException → HRESULT = E_INVALIDARG (0x80070057)

DCOM: test-dcom.vbs را ببین. کلاس روی سرور ثبت شود، در dcomcnfg مجوز Launch/Activation بدهید، فایروال: TCP 135 + پورت‌های RPC.
نکته: اگر کلاینت ۳۲ بیتی دارید (مثل Excel ۳۲ بیتی)، regasm نسخه‌ی Framework (نه Framework64) را اجرا کنید.
