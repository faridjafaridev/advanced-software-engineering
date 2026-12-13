# تمرین ۴: مولفه نرم‌افزاری تحت مدل استاندارد COM با پایتون و فلسک

**نام و نام خانوادگی:** مرتضی نبوی

**شماره دانشجویی:** 405119210

**زبان برنامه‌نویسی و نسخه:** Python 3.15

## معرفی

در این تمرین یک مولفه نرم‌افزاری تحت مدل استاندارد **COM (Component Object Model)** در فایل `com_component.py` پیاده‌سازی شده است. سپس وب‌سرویس فلسک (`app.py`) از طریق `win32com.client.Dispatch` این مولفه را فراخوانی می‌کند.

## روش اجرای برنامه

نصب پیش‌نیازها:

```bash
pip install -r requirements.txt
```

ثبت مولفه COM در ویندوز (یک بار):

```bash
python com_component.py --register
```

اجرای وب‌سرویس فلسک:

```bash
python app.py
```

## تست در مرورگر

```text
http://127.0.0.1:5000/
http://127.0.0.1:5000/calc?op=add&a=12&b=8
http://127.0.0.1:5000/calc?op=mul&a=5&b=4
http://127.0.0.1:5000/calc?op=discount&a=100000&b=10
```

اجرای تست‌ها:

```bash
python test_app.py
```
