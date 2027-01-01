# 🚀 نمونه‌های اجرایی

## سناریوی کامل: از نصب تا تست

### مرحله ۱: نصب و اجرا

pip install -r requirements.txt
python fruit_inventory_service.py
سرویس روی http://localhost:5001 آماده است.

---

مرحله ۲: تست سلامت

curl http://localhost:5001/health
خروجی:
```json
{"status":"ok","service":"fruit-inventory"}
```
---

مرحله ۳: افزودن میوه
```bash
curl -X POST http://localhost:5001/fruits \
  -H "Content-Type: application/json" \
  -d '{"name":"سیب"}'
```

خروجی:
```json
{
  "message": "«سیب» اضافه شد",
  "name": "سیب",
  "available": ["سیب"]
}
```
---

مرحله ۴: افزودن میوه‌ی دیگر
```bash
curl -X POST http://localhost:5001/fruits \
  -H "Content-Type: application/json" \
  -d '{"name":"موز"}'
```
---

مرحله ۵: تست تکراری
```bash
curl -X POST http://localhost:5001/fruits \
  -H "Content-Type: application/json" \
  -d '{"name":"سیب"}'
```

خروجی:
```json
{
  "message": "«سیب» از قبل موجود بود",
  "name": "سیب",
  "available": ["سیب", "موز"]
}
```
---

مرحله ۶: لیست همه
```bash
curl http://localhost:5001/fruits
خروجی:

{"count":2,"fruits":["سیب","موز"]}
```
---

مرحله ۷: بررسی وجود
```bash
curl http://localhost:5001/fruits/سیب
خروجی:

{"name":"سیب","available":true}
```
---

مرحله ۸: حذف میوه
```bash
curl -X DELETE http://localhost:5001/fruits/سیب
خروجی:

{"message":"«سیب» حذف شد","available":["موز"]}
```
---

مرحله ۹: افزودن گروهی
```bash
curl -X POST http://localhost:5001/fruits/bulk \
  -H "Content-Type: application/json" \
  -d '{"names":["پرتقال","انار","موز","سیب"]}'
  ```

خروجی:
```json
{
  "added": ["پرتقال", "انار", "سیب"],
  "skipped": ["موز"],
  "available": ["انار", "سیب", "موز", "پرتقال"]
}
```
---

مرحله ۱۰: آمار نهایی

curl http://localhost:5001/fruits/statistics
خروجی:
```json
{
  "total": 4,
  "empty": false,
  "fruits": ["انار", "سیب", "موز", "پرتقال"]
}
```
---

استفاده با Python
```python
import requests

BASE = "http://localhost:5001"

# افزودن میوه
r = requests.post(f"{BASE}/fruits", json={"name": "apple"})
print(r.json())

# دریافت لیست
r = requests.get(f"{BASE}/fruits")
print(r.json())

# حذف میوه
r = requests.delete(f"{BASE}/fruits/apple")
print(r.json())
```
---

استفاده با Postman

1. Postman را باز کنید
2. یک Collection جدید بسازید
3. Request ها را با آدرس http://localhost:5001/fruits اضافه کنید
4. برای بدنه از Body → raw → JSON استفاده کنید

---

مستندات تعاملی Swagger

مستطیل مرورگر را باز کنید:

http://localhost:5001/apidocs
می‌توانید تمام Endpoints را به‌صورت تعاملی تست کنید — بدون نیاز به curl یا Postman. ✅


---

## 🎓 خلاصه‌ی مستندات ارائه‌شده

| فایل | محتوا |
|------|--------|
| **`fruit_inventory_service.py`** | کد منبع با Docstring فارسی + Swagger YAML |
| **`requirements.txt`** | تمام وابستگی‌ها با نسخه‌ی دقیق |
| **`README.md`** | معرفی، نصب، اجرا، معماری، نکات طراحی |
| **`API_DOCS.md`** | مستندات تفصیلی هر Endpoint + مثال + کدهای خطا |
| **`test_service.py`** | ۲۰ تست واحد پوشش‌دهنده‌ی تمام مسیرها |
| **`examples.md`** | سناریوی کامل گام‌به‌گام با curl |

---

## ▶️ خلاصه‌ی اجرا

bash
# ۱. نصب
pip install -r requirements.txt

# ۲. اجرا
python fruit_inventory_service.py

# ۳. تست‌ها
pytest test_service.py -v

# ۴. مستندات تعاملی
# مرورگر: http://localhost:5001/apidocs

# ۵. تست دستی
```bash
curl http://localhost:5001/health
```