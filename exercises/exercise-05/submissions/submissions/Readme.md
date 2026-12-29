# وب‌سرویس ثبت سفارش (SOAP / WSDL) با ASP.NET Core

این پروژه یک تمرین دانشگاهی ساده با **ASP.NET Core** است که نحوه ایجاد و انتشار یک سرویس مبتنی بر **SOAP** و **WSDL** را بدون وابستگی به کتابخانه‌های جانبی (مانند CoreWCF) نمایش می‌دهد. در این پروژه سه سرویس مجزا با هم همکاری می‌کنند تا عملیات ثبت سفارش را انجام دهند.

## معماری و سرویس‌ها

منطق برنامه در سه سرویس جداگانه پیاده‌سازی شده است:

1. **سرویس انبار (`InventoryService`):** نگهداری لیست کالاها (`Product`)، بررسی موجودی کافی و کسر موجودی پس از ثبت سفارش.
2. **سرویس قیمت‌گذاری (`PricingService`):** محاسبه مبلغ نهایی و اعمال **۱۰ درصد تخفیف** در صورت خرید ۳ عدد یا بیشتر.
3. **سرویس سفارش (`OrderService`):** هماهنگ‌کننده اصلی که با استفاده از دو سرویس دیگر، سفارش را اعتبارسنجی و نهایی می‌کند.

## نحوه اجرا

1. ترمینال را در پوشه پروژه باز کنید و دستور زیر را اجرا نمایید:
   ```bash
   dotnet run
   ```
2. پورت اجرا شده (مثلاً `http://localhost:5000`) را از خروجی کنسول بردارید.

## دریافت سند WSDL

برای مشاهده قرارداد سرویس (WSDL)، آدرس زیر را در مرورگر باز کنید:

```text
http://localhost:5000/OrderService.svc?wsdl
```

*(در صورتی که پارامتر `?wsdl` را ارسال نکنید، یک پیام متنی راهنما نمایش داده می‌شود.)*

## نحوه تست سرویس (ارسال درخواست SOAP)

برای تست عملیات `PlaceOrder` می‌توانید از **Postman**، **SoapUI** یا ترمینال استفاده کنید.

### نمونه درخواست با `curl`

```bash
curl -X POST http://localhost:5000/OrderService.svc \
  -H "Content-Type: text/xml; charset=utf-8" \
  -d '<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <PlaceOrderRequest xmlns="http://example.org/order-service">
      <ProductId>1</ProductId>
      <Quantity>3</Quantity>
    </PlaceOrderRequest>
  </soap:Body>
</soap:Envelope>'
```

### پاسخ مورد انتظار

```xml
<?xml version="1.0" encoding="utf-8"?>
<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
  <soap:Body>
    <PlaceOrderResponse xmlns="http://example.org/order-service">
      <IsSuccess>true</IsSuccess>
      <Message>ثبت شد: لپ‌تاپ x3</Message>
      <FinalPrice>94500000</FinalPrice>
    </PlaceOrderResponse>
  </soap:Body>
</soap:Envelope>
```