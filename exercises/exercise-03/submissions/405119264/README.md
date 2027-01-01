این کد یک ماژول پایتون برای مدیریت میوه‌ها با استفاده از **set (مجموعه)** است. دو مجموعه اصلی از فایل `data_store` وارد می‌شوند:

405119264- امیرحسین احمدی

- `available_fruits`: میوه‌های موجود در انبار
- `sold_fruits`: میوه‌های فروخته‌شده

سپس چند تابع برای ثبت، فروش و نمایش میوه‌ها تعریف شده و در پایان یک منوی کنسولی برای تست تعاملی ساخته شده است.

---

## ۱. وارد کردن داده‌ها

```python
from data_store import available_fruits, sold_fruits
```

این خط دو مجموعه را از فایل `data_store.py` وارد می‌کند. این مجموعه‌ها احتمالاً از قبل با چند میوه مقداردهی شده‌اند و در طول برنامه تغییر می‌کنند.

---

## ۲. تابع `add_fruit`

```python
def add_fruit(available, fruit):
    available.add(fruit)
    return f" میوه «{fruit}» ثبت شد."
```

این تابع یک میوه جدید را به مجموعه موجود اضافه می‌کند.

- `available.add(fruit)`: میوه را به set اضافه می‌کند.
- چون set تکراری ذخیره نمی‌کند، اگر میوه از قبل وجود داشته باشد، چیزی تغییر نمی‌کند.
- در هر حال پیام موفقیت برمی‌گرداند.

نکته: این تابع بررسی نمی‌کند که میوه قبلاً وجود داشته یا نه؛ فقط پیام ثبت شدن می‌دهد.

---

## ۳. تابع `sell_fruit`

```python
def sell_fruit(available, sold, fruit):
    if fruit in available:
        available.remove(fruit)
        sold.add(fruit)
        return f" میوه «{fruit}» فروخته شد."
    return f" میوه «{fruit}» در انبار نیست."
```

این تابع میوه را می‌فروشد:

1. اگر میوه در مجموعه `available` باشد:
   - از مجموعه موجود حذف می‌شود: `available.remove(fruit)`
   - به مجموعه فروخته‌شده اضافه می‌شود: `sold.add(fruit)`
   - پیام موفقیت برگردانده می‌شود.
2. اگر میوه در انبار نباشد:
   - پیام «در انبار نیست» برگردانده می‌شود.

---

## ۴. تابع `get_available`

```python
def get_available(available):
    return available
```

این تابع همان مجموعه میوه‌های موجود را برمی‌گرداند. توجه کنید که کپی نمی‌گیرد؛ همان شیء set برگردانده می‌شود.

---

## ۵. تابع `get_sold`

```python
def get_sold(sold):
    return sold
```

این تابع مجموعه میوه‌های فروخته‌شده را برمی‌گرداند. این هم همان شیء set است، نه کپی.

---

## ۶. تابع `get_unsold`

```python
def get_unsold(available, sold):
    return available - sold
```

این تابع تفاضل دو مجموعه را محاسبه می‌کند:

- `available - sold`: میوه‌هایی که در `available` هستند ولی در `sold` نیستند.

خروجی یک set جدید است.

نکته مهم: چون در تابع فروش، میوه فروخته‌شده از `available` حذف می‌شود، معمولاً `available - sold` برابر خود `available` می‌شود؛ چون میوه فروخته‌شده دیگر در `available` نیست. با این حال این تابع از نظر مفهومی میوه‌های موجود ولی فروش‌نرفته را برمی‌گرداند.

---

## ۷. تابع `get_all`

```python
def get_all(available, sold):
    return available | sold
```

این تابع اجتماع دو مجموعه را برمی‌گرداند:

- `available | sold`: همه میوه‌هایی که یا موجود هستند یا فروخته شده‌اند.

خروجی یک set جدید است و میوه‌های تکراری فقط یک بار در آن می‌آیند.

---

## ۸. تابع `run_console`

```python
def run_console():
    while True:
        print("\n--- نسخه کنسولی ---")
        print("1. ثبت میوه")
        print("2. فروش میوه")
        print("3. نمایش موجود")
        print("4. نمایش فروخته‌شده")
        print("5. نمایش فروش‌نرفته")
        print("6. نمایش همه")
        print("7. بازگشت به منوی اصلی")

        choice = input("انتخاب: ").strip()
```

این تابع یک منوی کنسولی می‌سازد و در یک حلقه بی‌نهایت اجرا می‌شود تا کاربر گزینه ۷ را انتخاب کند.

- `while True`: تا زمانی که کاربر خارج نشود، منو تکرار می‌شود.
- منو گزینه‌های ۱ تا ۷ را چاپ می‌کند.
- `input(...).strip()`: ورودی کاربر را می‌گیرد و فاصله‌های اضافی ابتدا و انتها را حذف می‌کند.

---

### گزینه ۱: ثبت میوه

```python
if choice == "1":
    fruit = input("نام میوه: ").strip()
    print(add_fruit(available_fruits, fruit))
```

نام میوه را از کاربر می‌گیرد و با تابع `add_fruit` به مجموعه موجود اضافه می‌کند و پیام برگشتی را چاپ می‌کند.

---

### گزینه ۲: فروش میوه

```python
elif choice == "2":
    fruit = input("نام میوه: ").strip()
    print(sell_fruit(available_fruits, sold_fruits, fruit))
```

نام میوه را می‌گیرد و با تابع `sell_fruit` آن را از موجود کم و به فروخته‌شده‌ها اضافه می‌کند و پیام نتیجه را چاپ می‌کند.

---

### گزینه ۳: نمایش موجود

```python
elif choice == "3":
    print(" موجود:", get_available(available_fruits))
```

مجموعه میوه‌های موجود را چاپ می‌کند.

---

### گزینه ۴: نمایش فروخته‌شده

```python
elif choice == "4":
    print(" فروخته:", get_sold(sold_fruits))
```

مجموعه میوه‌های فروخته‌شده را چاپ می‌کند.

---

### گزینه ۵: نمایش فروش‌نرفته

```python
elif choice == "5":
    print(" فروش‌نرفته:", get_unsold(available_fruits, sold_fruits))
```

میوه‌های موجود ولی فروش‌نرفته را با تفاضل مجموعه‌ها چاپ می‌کند.

---

### گزینه ۶: نمایش همه

```python
elif choice == "6":
    print(" همه:", get_all(available_fruits, sold_fruits))
```

اجتماع مجموعه موجود و فروخته‌شده را چاپ می‌کند؛ یعنی همه میوه‌ها.

---

### گزینه ۷: خروج

```python
elif choice == "7":
    print("بازگشت به منوی اصلی...")
    return
```

پیام خروج را چاپ می‌کند و با `return` از تابع `run_console` خارج می‌شود. چون این تابع در حلقه `while True` است، `return` باعث پایان حلقه و بازگشت به فراخواننده می‌شود.

---

### گزینه نامعتبر

```python
else:
    print("انتخاب نامعتبر!")
```

اگر کاربر عددی غیر از ۱ تا ۷ وارد کند، پیام خطا چاپ می‌شود و منو دوباره تکرار می‌شود.

---

## ۹. اجرای مستقیم فایل

```python
if __name__ == "__main__":
    run_console()
```

این بخش باعث می‌شود اگر فایل مستقیماً اجرا شود، تابع `run_console()` اجرا شود و منوی کنسولی باز شود. اما اگر این فایل از فایل دیگری import شود، منو به‌طور خودکار اجرا نمی‌شود و فقط توابع قابل استفاده هستند.

---

## خلاصه کلی

این کد یک سیستم ساده مدیریت میوه با `set` است:

- `add_fruit`: افزودن میوه به موجودی
- `sell_fruit`: فروش میوه و انتقال آن از موجود به فروخته‌شده
- `get_available`: نمایش موجودی
- `get_sold`: نمایش فروخته‌شده‌ها
- `get_unsold`: نمایش موجود ولی فروش‌نرفته
- `get_all`: نمایش همه میوه‌ها
- `run_console`: منوی تعاملی برای استفاده از این توابع

از ویژگی‌های مهم `set` استفاده شده است: عدم ذخیره تکراری، عملگر `-` برای تفاضل و عملگر `|` برای اجتماع.

این کد یک **رابط گرافیکی (GUI)** با استفاده از کتابخانه `tkinter` برای مدیریت میوه‌ها می‌سازد. برخلاف فایل قبلی که کنسولی بود، اینجا کاربر با دکمه‌ها و کادر ورودی کار می‌کند. داده‌ها همان دو مجموعه `available_fruits` و `sold_fruits` از فایل `data_store` هستند.

---

## ۱. وارد کردن داده‌ها

```python
from data_store import available_fruits, sold_fruits
```

دو مجموعه اصلی (موجود و فروخته‌شده) از فایل `data_store.py` وارد می‌شوند. این مجموعه‌ها در طول اجرای برنامه تغییر می‌کنند و بین دکمه‌ها مشترک هستند.

---

## ۲. تعریف تابع `run_gui`

```python
def run_gui():
    import tkinter as tk
    from tkinter import messagebox
```

- کل رابط گرافیکی داخل یک تابع قرار گرفته است.
- `tkinter` و `messagebox` **داخل تابع** import می‌شوند، نه در بالای فایل. دلیلش این است که اگر این فایل فقط import شود (بدون اجرا)، tkinter بارگذاری نشود و مشکلی پیش نیاید.
- `messagebox` برای نمایش پیام‌های هشدار و خطا استفاده می‌شود.

---

## ۳. ساخت پنجره اصلی

```python
root = tk.Tk()
root.title("سرویس گرافیکی میوه")
root.geometry("800x550")
```

- `tk.Tk()`: پنجره اصلی برنامه را می‌سازد.
- `title`: عنوان پنجره را تعیین می‌کند.
- `geometry("800x550")`: اندازه پنجره را ۸۰۰ در ۵۵۰ پیکسل تنظیم می‌کند.

---

## ۴. ساخت Frame چپ (پنل دکمه‌ها)

```python
button_frame = tk.Frame(root, bg="#34495e", width=260)
button_frame.pack(side=tk.LEFT, fill=tk.Y)
button_frame.pack_propagate(False)
```

- یک `Frame` (قاب) در سمت چپ پنجره ساخته می‌شود.
- `bg="#34495e"`: رنگ پس‌زمینه آبی تیره.
- `width=260`: عرض قاب ۲۶۰ پیکسل.
- `pack(side=tk.LEFT, fill=tk.Y)`: قاب به سمت چپ چسبیده و تمام ارتفاع پنجره را پر می‌کند.
- `pack_propagate(False)`: جلوگیری از تغییر اندازه قاب بر اساس محتویاتش؛ یعنی عرض ۲۶۰ حفظ می‌شود.

### برچسب عنوان

```python
tk.Label(button_frame, text=" فروشگاه میوه", bg="#34495e",
         fg="white", font=("Tahoma", 14, "bold")).pack(pady=15)
```

یک برچسب با متن «فروشگاه میوه»، رنگ متن سفید، فونت Tahoma اندازه ۱۴ و پررنگ، با فاصله عمودی ۱۵ پیکسل.

### برچسب ورودی و کادر ورودی

```python
tk.Label(button_frame, text="نام میوه:", bg="#34495e",
         fg="white", font=("Tahoma", 10)).pack()

entry = tk.Entry(button_frame, font=("Tahoma", 11), width=20, justify="center")
entry.pack(pady=5)
```

- یک برچسب «نام میوه:» بالای کادر ورودی.
- `entry`: کادر متنی تک‌خطی برای وارد کردن نام میوه.
  - `width=20`: عرض ۲۰ کاراکتر.
  - `justify="center"`: متن وارد شده وسط‌چین نمایش داده می‌شود.

---

## ۵. ساخت Frame راست (پنل خروجی)

```python
output_frame = tk.Frame(root, bg="#ecf0f1", padx=15, pady=15)
output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
```

- قاب دوم در سمت راست پنجره.
- `bg="#ecf0f1"`: رنگ پس‌زمینه خاکستری روشن.
- `padx` و `pady`: فاصله داخلی ۱۵ پیکسل.
- `pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)`: قاب به سمت راست چسبیده، تمام فضای باقی‌مانده را پر می‌کند و با تغییر اندازه پنجره بزرگ/کوچک می‌شود.

### برچسب و کادر خروجی

```python
tk.Label(output_frame, text=" نتیجه عملیات", bg="#ecf0f1",
         font=("Tahoma", 13, "bold")).pack(pady=5)

output_text = tk.Text(output_frame, font=("Tahoma", 11),
                      bg="white", bd=2, relief="groove", wrap="word")
output_text.pack(fill=tk.BOTH, expand=True, pady=10)
```

- برچسب عنوان «نتیجه عملیات».
- `output_text`: کادر متنی چندخطی برای نمایش نتایج.
  - `bg="white"`: پس‌زمینه سفید.
  - `bd=2`: حاشیه ۲ پیکسلی.
  - `relief="groove"`: ظاهر حاشیه فرورفته.
  - `wrap="word"`: شکستن خطوط بر اساس کلمه (نه کاراکتر).
  - `fill=tk.BOTH, expand=True`: کادر تمام فضای قاب را پر می‌کند.

### پیام اولیه

```python
output_text.insert(tk.END, "به سرویس گرافیکی خوش آمدید!")
```

هنگام باز شدن پنجره، یک پیام خوش‌آمدگویی در کادر خروجی نمایش داده می‌شود.

---

## ۶. تابع کمکی `show`

```python
def show(msg):
    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, msg)
```

این تابع محتوای کادر خروجی را پاک و متن جدید را جایگزین می‌کند:

- `delete("1.0", tk.END)`: از ابتدای خط اول تا انتهای متن را پاک می‌کند.
- `insert(tk.END, msg)`: متن جدید را در انتها (یعنی ابتدای کادر خالی‌شده) درج می‌کند.

---

## ۷. توابع دکمه‌ها

### تابع `add_fruit` (ثبت میوه)

```python
def add_fruit():
    fruit = entry.get().strip()
    if not fruit:
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
        return
    available_fruits.add(fruit)
    entry.delete(0, tk.END)
    show(f" «{fruit}» ثبت شد.\n\nموجود: {available_fruits}")
```

مراحل:
1. `entry.get().strip()`: متن کادر ورودی را می‌خواند و فاصله‌های اضافی را حذف می‌کند.
2. اگر خالی باشد، با `messagebox.showwarning` هشدار می‌دهد و خارج می‌شود.
3. میوه را به `available_fruits` اضافه می‌کند.
4. کادر ورودی را پاک می‌کند: `entry.delete(0, tk.END)`.
5. نتیجه و مجموعه موجود را در کادر خروجی نمایش می‌دهد.

نکته: مثل نسخه کنسولی، اینجا هم بررسی نمی‌شود که میوه قبلاً وجود داشته یا نه؛ فقط پیام ثبت می‌دهد.

---

### تابع `sell_fruit` (فروش میوه)

```python
def sell_fruit():
    fruit = entry.get().strip()
    if not fruit:
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
        return
    if fruit in available_fruits:
        available_fruits.remove(fruit)
        sold_fruits.add(fruit)
        entry.delete(0, tk.END)
        show(f" «{fruit}» فروخته شد.\n\nموجود: {available_fruits}\nفروخته: {sold_fruits}")
    else:
        messagebox.showerror("خطا", f"«{fruit}» در انبار نیست!")
```

مراحل:
1. خواندن نام میوه از کادر ورودی و بررسی خالی نبودن.
2. اگر میوه در `available_fruits` باشد:
   - از موجود حذف می‌شود.
   - به `sold_fruits` اضافه می‌شود.
   - کادر ورودی پاک می‌شود.
   - نتیجه و هر دو مجموعه در کادر خروجی نمایش داده می‌شود.
3. اگر میوه در انبار نباشد:
   - با `messagebox.showerror` پیام خطا نمایش داده می‌شود.

---

### تابع `show_available` (نمایش موجود)

```python
def show_available():
    show(f" موجود:\n{available_fruits}")
```

مجموعه میوه‌های موجود را در کادر خروجی نمایش می‌دهد.

---

### تابع `show_sold` (نمایش فروخته‌شده)

```python
def show_sold():
    show(f" فروخته‌شده:\n{sold_fruits}")
```

مجموعه میوه‌های فروخته‌شده را نمایش می‌دهد.

---

### تابع `show_unsold` (نمایش فروش‌نرفته)

```python
def show_unsold():
    show(f" فروش‌نرفته:\n{available_fruits - sold_fruits}")
```

با عملگر تفاضل `-` میوه‌های موجود ولی فروش‌نرفته را محاسبه و نمایش می‌دهد.

---

### تابع `show_all` (نمایش همه)

```python
def show_all():
    show(f" همه:\n{available_fruits | sold_fruits}")
```

با عملگر اجتماع `|` همه میوه‌ها (موجود + فروخته‌شده) را نمایش می‌دهد.

---

## ۸. ساخت دکمه‌ها

```python
style = {"width": 22, "font": ("Tahoma", 10), "pady": 4,
         "bd": 0, "cursor": "hand2"}
```

یک دیکشنری از تنظیمات مشترک برای همه دکمه‌ها:

- `width=22`: عرض ۲۲ کاراکتر.
- `font=("Tahoma", 10)`: فونت Tahoma اندازه ۱۰.
- `pady=4`: فاصله عمودی داخلی.
- `bd=0`: بدون حاشیه.
- `cursor="hand2"`: نشانگر ماوس به شکل دست هنگام قرار گرفتن روی دکمه.

سپس دکمه‌ها ساخته می‌شوند:

```python
tk.Button(button_frame, text="۱. ثبت میوه", bg="#27ae60",
          fg="white", command=add_fruit, **style).pack(pady=3)
tk.Button(button_frame, text="۲. فروش میوه", bg="#e74c3c",
          fg="white", command=sell_fruit, **style).pack(pady=3)
tk.Button(button_frame, text="۳. نمایش موجود", bg="#3498db",
          fg="white", command=show_available, **style).pack(pady=3)
tk.Button(button_frame, text="۴. نمایش فروخته‌شده", bg="#3498db",
          fg="white", command=show_sold, **style).pack(pady=3)
tk.Button(button_frame, text="۵. نمایش فروش‌نرفته", bg="#3498db",
          fg="white", command=show_unsold, **style).pack(pady=3)
tk.Button(button_frame, text="۶. نمایش همه", bg="#3498db",
          fg="white", command=show_all, **style).pack(pady=3)
tk.Button(button_frame, text="۷. بستن پنجره", bg="#7f8c8d",
          fg="white", command=root.destroy, **style).pack(pady=20)
```

هر دکمه:
- `text`: متن فارسی با شماره.
- `bg`: رنگ پس‌زمینه:
  - سبز (`#27ae60`) برای ثبت
  - قرمز (`#e74c3c`) برای فروش
  - آبی (`#3498db`) برای نمایش‌ها
  - خاکستری (`#7f8c8d`) برای بستن
- `fg="white"`: رنگ متن سفید.
- `command`: تابعی که با کلیک اجرا می‌شود.
- `**style`: تنظیمات مشترک از دیکشنری style.
- `pack(pady=3)`: چیده شدن با فاصله عمودی ۳ پیکسل (دکمه بستن ۲۰ پیکسل).

دکمه هفتم `command=root.destroy` دارد که پنجره را می‌بندد و برنامه را پایان می‌دهد.

---

## ۹. اجرای حلقه پنجره

```python
root.mainloop()
```

`mainloop()` حلقه رویدادهای tkinter را اجرا می‌کند. تا زمانی که کاربر پنجره را نبندد، برنامه در این حلقه منتظر کلیک‌ها و ورودی‌ها می‌ماند. وقتی پنجره بسته شود (با دکمه ۷ یا ضربدر بالای پنجره)، این تابع برمی‌گردد و برنامه پایان می‌یابد.

---

## ۱۰. اجرای مستقیم فایل

```python
if __name__ == "__main__":
    run_gui()
```

اگر فایل مستقیماً اجرا شود، تابع `run_gui()` فراخوانی می‌شود و پنجره گرافیکی باز می‌شود. اگر این فایل از جای دیگری import شود، پنجره به‌طور خودکار باز نمی‌شود و فقط تابع `run_gui` در دسترس است.

---

## خلاصه کلی

این کد یک **رابط گرافیکی کامل** برای همان سیستم مدیریت میوه می‌سازد:

| بخش | توضیح |
|-----|-------|
| پنجره اصلی | ۸۰۰×۵۵۰ پیکسل با عنوان «سرویس گرافیکی میوه» |
| پنل چپ | کادر ورودی نام میوه + ۷ دکمه رنگی |
| پنل راست | کادر متنی برای نمایش نتایج |
| دکمه‌ها | ثبت، فروش، نمایش موجود/فروخته/فروش‌نرفته/همه، بستن |
| پیام‌ها | هشدار برای ورودی خالی، خطا برای میوه ناموجود |
| داده‌ها | دو مجموعه `available_fruits` و `sold_fruits` از `data_store` |

تفاوت‌های اصلی با نسخه کنسولی:
- به‌جای `input` و `print` از کادر ورودی و کادر متنی استفاده می‌شود.
- به‌جای منوی متنی، دکمه‌های گرافیکی وجود دارد.
- خطاها با پنجره‌های پاپ‌آپ (`messagebox`) نمایش داده می‌شوند.
- منطق مجموعه‌ها (set) دقیقاً همان است: افزودن، حذف، تفاضل `-` و اجتماع `|`.

این کد **فایل اصلی (main)** برنامه است که نقش هماهنگ‌کننده بین دو سرویس کنسولی و گرافیکی را دارد. در واقع این فایل نقطه شروع برنامه است و کاربر از اینجا انتخاب می‌کند که کدام رابط کاربری اجرا شود.

---

## ۱. وارد کردن سرویس‌ها

```python
from console_service import run_console
from gui_service import run_gui
```

اینجا دو تابع از دو فایل جداگانه import می‌شوند:

- `run_console`: تابع اجرای سرویس کنسولی (همان کدی که در فایل اول توضیح داده شد).
- `run_gui`: تابع اجرای سرویس گرافیکی (همان کدی که در فایل دوم توضیح داده شد).

نکته مهم: هر دو سرویس از **همان داده‌های مشترک** (`available_fruits` و `sold_fruits` در `data_store`) استفاده می‌کنند. یعنی اگر در سرویس کنسولی میوه‌ای ثبت کنید و بعد به سرویس گرافیکی بروید، آن میوه در سرویس گرافیکی هم دیده می‌شود (چون هر دو به یک set مشترک اشاره می‌کنند).

---

## ۲. تعریف تابع `main`

```python
def main():
    while True:
        print("\n===== سرویس اصلی مدیریت میوه =====")
        print("1. اجرای سرویس کنسولی")
        print("2. اجرای سرویس گرافیکی")
        print("3. خروج از برنامه")
        choice = input("کدام سرویس اجرا شود؟ ").strip()
```

### ساختار کلی

- `while True`: یک حلقه بی‌نهایت که تا زمانی که کاربر گزینه خروج (۳) را انتخاب نکند، ادامه دارد.
- در هر تکرار، منوی اصلی با سه گزینه چاپ می‌شود:
  1. اجرای سرویس کنسولی
  2. اجرای سرویس گرافیکی
  3. خروج از برنامه
- `input(...).strip()`: ورودی کاربر را می‌گیرد و فاصله‌های اضافی ابتدا و انتها را حذف می‌کند.

---

## ۳. گزینه ۱: اجرای سرویس کنسولی

```python
if choice == "1":
    print("\n>>> در حال اجرای سرویس کنسولی...")
    run_console()
```

- پیام «در حال اجرای سرویس کنسولی...» چاپ می‌شود.
- سپس تابع `run_console()` فراخوانی می‌شود.
- این تابع منوی کنسولی میوه (ثبت، فروش، نمایش‌ها و...) را باز می‌کند.
- وقتی کاربر در منوی کنسولی گزینه ۷ (بازگشت به منوی اصلی) را بزند، `run_console` با `return` تمام می‌شود و کنترل **به همین `main` برمی‌گردد**.
- سپس حلقه `while True` دوباره منوی اصلی را چاپ می‌کند و کاربر می‌تواند سرویس دیگری انتخاب کند.

نکته: توجه کنید که `run_console` یک حلقه داخلی دارد و تا وقتی کاربر گزینه بازگشت را نزند، اجرا می‌شود. بعد از بازگشت، دوباره منوی اصلی نمایش داده می‌شود.

---

## ۴. گزینه ۲: اجرای سرویس گرافیکی

```python
elif choice == "2":
    print("\n>>> در حال اجرای سرویس گرافیکی...")
    run_gui()
```

- پیام «در حال اجرای سرویس گرافیکی...» چاپ می‌شود.
- سپس تابع `run_gui()` فراخوانی می‌شود.
- این تابع پنجره tkinter را می‌سازد و `root.mainloop()` را اجرا می‌کند.
- تا زمانی که کاربر پنجره گرافیکی را نبندد (با دکمه «بستن پنجره» یا ضربدر بالای پنجره)، برنامه در `mainloop` می‌ماند.
- وقتی پنجره بسته شود، `run_gui` برمی‌گردد و کنترل **به همین `main` برمی‌گردد**.
- سپس حلقه `while True` دوباره منوی اصلی را چاپ می‌کند.

نکته: برخلاف سرویس کنسولی که یک حلقه داخلی دارد و کاربر باید گزینه ۷ را بزند، سرویس گرافیکی با بستن پنجره تمام می‌شود. پس از بستن پنجره، دوباره منوی اصلی ظاهر می‌شود.

---

## ۵. گزینه ۳: خروج از برنامه

```python
elif choice == "3":
    print("خداحافظ! ")
    break
```

- پیام خداحافظی چاپ می‌شود.
- `break`: از حلقه `while True` خارج می‌شود.
- بعد از شکستن حلقه، تابع `main` تمام می‌شود و برنامه به پایان می‌رسد.

---

## ۶. گزینه نامعتبر

```python
else:
    print("انتخاب نامعتبر!")
```

اگر کاربر چیزی غیر از ۱، ۲ یا ۳ وارد کند (مثلاً «۴» یا «abc»)، پیام خطا چاپ می‌شود و حلقه دوباره منوی اصلی را نشان می‌دهد.

---

## ۷. اجرای برنامه

```python
if __name__ == "__main__":
    main()
```

این بخش باعث می‌شود:
- اگر فایل مستقیماً اجرا شود (مثلاً `python main.py`)، تابع `main()` اجرا شود و منوی اصلی باز شود.
- اگر این فایل از فایل دیگری import شود، منو به‌طور خودکار اجرا نمی‌شود و فقط تابع `main` در دسترس است.

---

## خلاصه کلی و جریان اجرا

### نمای کلی

```
main.py
  ├── console_service.py  →  run_console()
  └── gui_service.py      →  run_gui()
          ↓
      data_store.py (available_fruits, sold_fruits)
```

### جریان اجرای برنامه

1. کاربر `python main.py` را اجرا می‌کند.
2. تابع `main()` شروع می‌شود و منوی اصلی نمایش داده می‌شود.
3. کاربر یکی از سه گزینه را انتخاب می‌کند:

   **گزینه ۱ (کنسولی):**
   - `run_console()` اجرا می‌شود.
   - منوی کنسولی میوه باز می‌شود.
   - کاربر میوه ثبت/فروش می‌کند یا نمایش می‌گیرد.
   - با زدن گزینه ۷، از منوی کنسولی خارج و به منوی اصلی برمی‌گردد.

   **گزینه ۲ (گرافیکی):**
   - `run_gui()` اجرا می‌شود.
   - پنجره tkinter باز می‌شود.
   - کاربر با دکمه‌ها کار می‌کند.
   - با بستن پنجره، به منوی اصلی برمی‌گردد.

   **گزینه ۳ (خروج):**
   - پیام خداحافظی و پایان برنامه.

4. بعد از هر بار بازگشت از سرویس‌ها، دوباره منوی اصلی نمایش داده می‌شود.

### نکات مهم

- **داده‌های مشترک**: هر دو سرویس به یک `data_store` مشترک متصل‌اند. تغییرات در یکی در دیگری هم دیده می‌شود.
- **حلقه اصلی**: `while True` در `main` تا خروج کامل برنامه ادامه دارد.
- **حلقه‌های داخلی**: سرویس کنسولی حلقه داخلی خودش را دارد (تا گزینه ۷)، سرویس گرافیکی با `mainloop` تا بستن پنجره اجرا می‌شود.
- **جداسازی ماژول‌ها**: هر سرویس در فایل جداگانه است و `main.py` فقط نقش هماهنگ‌کننده را دارد. این ساختار ماژولار باعث می‌شود هر بخش مستقل قابل تست و نگهداری باشد.
- **نقطه ورود برنامه**: `if __name__ == "__main__"` تضمین می‌کند که فقط اجرای مستقیم این فایل، برنامه را شروع کند.

این فایل شامل **سه بخش اصلی** است که در واقع سه مرحله تکامل یک برنامه رابط گرافیکی مدیریت میوه را نشان می‌دهد:

1. **نسخه رویه‌ای (Procedural)**: کد مستقیم با متغیرهای سراسری
2. **نسخه شیءگرا با کلاس `ComFruitManager`**: کامپوننت قابل استفاده مجدد
3. **نمونه‌های استفاده**: اجرای یک یا دو نمونه از کامپوننت در یک پنجره

---

# بخش اول: نسخه رویه‌ای (کد مستقیم)

## ۱. وارد کردن کتابخانه‌ها

```python
import tkinter as tk
from tkinter import messagebox
```

- `tkinter`: کتابخانه اصلی رابط گرافیکی پایتون.
- `messagebox`: زیرماژول برای نمایش پیام‌های هشدار، خطا و اطلاع.

---

## ۲. داده‌ها (متغیرهای سراسری)

```python
available_fruits = set()
sold_fruits = set()
```

دو مجموعه خالی در سطح ماژول تعریف شده‌اند:

- `available_fruits`: میوه‌های موجود در انبار
- `sold_fruits`: میوه‌های فروخته‌شده

چون این دو متغیر **سراسری** هستند، همه توابع به آن‌ها دسترسی دارند. این ویژگی در نسخه دوم (کلاس) تغییر می‌کند.

---

## ۳. تابع `show_output`

```python
def show_output(message):
    output_text.delete("1.0", tk.END)
    output_text.insert(tk.END, message)
```

این تابع محتوای کادر خروجی را پاک کرده و متن جدید را جایگزین می‌کند.

- `output_text.delete("1.0", tk.END)`: از ابتدای خط اول (`1.0`) تا انتهای متن (`tk.END`) را پاک می‌کند.
- `output_text.insert(tk.END, message)`: متن جدید را در انتها (یعنی ابتدای کادر خالی‌شده) درج می‌کند.

نکته: `output_text` هنوز در کد تعریف نشده، اما چون این تابع بعداً صدا زده می‌شود و در آن زمان `output_text` ساخته شده است، مشکلی پیش نمی‌آید.

---

## ۴. تابع `add_fruit` (ثبت میوه)

```python
def add_fruit():
    fruit = entry.get().strip()

    if not fruit:
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
        return

    available_fruits.add(fruit)
    entry.delete(0, tk.END)
    show_output(f" میوه «{fruit}» با موفقیت ثبت شد.\n\nموجودی فعلی: {available_fruits}")
```

مراحل:

1. `entry.get().strip()`: خواندن نام میوه از کادر ورودی و حذف فاصله‌های اضافی.
2. اگر خالی بود: هشدار و خروج از تابع (`return`).
3. `available_fruits.add(fruit)`: افزودن میوه به مجموعه موجود.
4. `entry.delete(0, tk.END)`: خالی کردن کادر ورودی.
5. `show_output(...)`: نمایش پیام موفقیت و موجودی فعلی.

---

## ۵. تابع `sell_fruit` (فروش میوه)

```python
def sell_fruit():
    fruit = entry.get().strip()

    if not fruit:
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
        return

    if fruit in available_fruits:
        available_fruits.remove(fruit)
        sold_fruits.add(fruit)
        entry.delete(0, tk.END)
        show_output(f" میوه «{fruit}» فروخته شد.\n\nموجودی: {available_fruits}\nفروخته‌شده‌ها: {sold_fruits}")
    else:
        messagebox.showerror("خطا", f"میوه «{fruit}» در انبار موجود نیست!")
```

مراحل:

1. خواندن نام میوه و بررسی خالی نبودن.
2. اگر میوه در `available_fruits` باشد:
   - حذف از موجودی
   - افزودن به فروخته‌شده‌ها
   - خالی کردن ورودی
   - نمایش وضعیت جدید
3. اگر نباشد: پیام خطا با `showerror`.

---

## ۶. توابع نمایش

### `show_available`

```python
def show_available():
    show_output(f" میوه‌های موجود:\n{available_fruits}")
```

نمایش مجموعه موجودی.

### `show_sold`

```python
def show_sold():
    show_output(f" میوه‌های فروخته‌شده:\n{sold_fruits}")
```

نمایش مجموعه فروخته‌شده‌ها.

### `show_unsold`

```python
def show_unsold():
    unsold = available_fruits - sold_fruits
    show_output(f" میوه‌های فروش‌نرفته (تفاضل):\n{unsold}")
```

- عملگر `-`: تفاضل دو مجموعه. میوه‌هایی که در موجودی هستند ولی در فروخته‌شده‌ها نیستند.
- خروجی در متغیر `unsold` ذخیره و نمایش داده می‌شود.

### `show_all`

```python
def show_all():
    all_fruits = available_fruits | sold_fruits
    show_output(f" همه میوه‌ها (اجتماع):\n{all_fruits}")
```

- عملگر `|`: اجتماع دو مجموعه. همه میوه‌ها (موجود + فروخته‌شده) بدون تکرار.

---

## ۷. ساخت پنجره اصلی

```python
root = tk.Tk()
root.title("مدیریت ثبت و فروش میوه")
root.geometry("800x550")
```

- `tk.Tk()`: پنجره اصلی
- `title`: عنوان پنجره
- `geometry("800x550")`: اندازه ۸۰۰×۵۵۰ پیکسل

---

## ۸. Frame چپ (پنل دکمه‌ها)

```python
button_frame = tk.Frame(root, bg="#34495e", width=260)
button_frame.pack(side=tk.LEFT, fill=tk.Y)
button_frame.pack_propagate(False)
```

- Frame با پس‌زمینه آبی تیره و عرض ۲۶۰.
- `pack(side=tk.LEFT, fill=tk.Y)`: چسبیده به چپ، تمام ارتفاع.
- `pack_propagate(False)`: جلوگیری از تغییر عرض Frame با محتوا.

### عنوان و کادر ورودی

```python
title_label = tk.Label(button_frame, text=" فروشگاه میوه", bg="#34495e", fg="white", font=("Tahoma", 14, "bold"))
title_label.pack(pady=15)

entry_label = tk.Label(button_frame, text="نام میوه:", bg="#34495e", fg="white", font=("Tahoma", 10))
entry_label.pack()

entry = tk.Entry(button_frame, font=("Tahoma", 11), width=20, justify="center")
entry.pack(pady=5)
```

- برچسب عنوان فروشگاه (سفید، پررنگ، اندازه ۱۴).
- برچسب «نام میوه:».
- کادر ورودی با عرض ۲۰ کاراکتر و متن وسط‌چین.

### تنظیمات مشترک دکمه‌ها

```python
btn_style = {"width": 22, "font": ("Tahoma", 10), "pady": 4, "bd": 0, "cursor": "hand2"}
```

دیکشنری تنظیمات مشترک برای جلوگیری از تکرار کد:

- `width=22`: عرض ۲۲ کاراکتر
- `font=("Tahoma", 10)`: فونت
- `pady=4`: فاصله عمودی داخلی
- `bd=0`: بدون حاشیه
- `cursor="hand2"`: نشانگر دست

### دکمه‌ها

```python
btn1 = tk.Button(button_frame, text="۱. ثبت میوه جدید", bg="#27ae60", fg="white", command=add_fruit, **btn_style)
btn1.pack(pady=3)
# ... به همین ترتیب برای دکمه‌های ۲ تا ۷
```

هر دکمه:
- متن فارسی با شماره
- رنگ پس‌زمینه (سبز برای ثبت، قرمز برای فروش، آبی برای نمایش‌ها، خاکستری برای خروج)
- `command`: تابع مربوطه
- `**btn_style`: تنظیمات مشترک
- `pack(pady=3)`: چیدمان با فاصله عمودی

دکمه هفتم `command=root.destroy` دارد که پنجره را می‌بندد.

---

## ۹. Frame راست (پنل خروجی)

```python
output_frame = tk.Frame(root, bg="#ecf0f1", padx=15, pady=15)
output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

output_title = tk.Label(output_frame, text=" نتیجه عملیات", bg="#ecf0f1", font=("Tahoma", 13, "bold"))
output_title.pack(pady=5)

output_text = tk.Text(output_frame, font=("Tahoma", 11), bg="white", bd=2, relief="groove", wrap="word")
output_text.pack(fill=tk.BOTH, expand=True, pady=10)

welcome = "به برنامه مدیریت میوه خوش آمدید!\n\nاز منوی سمت چپ استفاده کنید."
output_text.insert(tk.END, welcome)
```

- `output_frame`: قاب راست با رنگ روشن و حاشیه داخلی ۱۵ پیکسل.
- `pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)`: پر کردن فضای باقی‌مانده.
- `output_title`: برچسب عنوان.
- `output_text`: کادر متنی چندخطی با شکستن بر اساس کلمه (`wrap="word"`).
- درج پیام خوش‌آمدگویی اولیه.

---

## ۱۰. اجرای حلقه اصلی

```python
root.mainloop()
```

`mainloop()` حلقه رویدادها را اجرا می‌کند. تا بسته شدن پنجره، برنامه منتظر کلیک‌ها و ورودی‌ها می‌ماند.

---

# بخش دوم: نسخه شیءگرا با کلاس `ComFruitManager`

این بخش **بازنویسی کامل بخش اول** به صورت یک **کامپوننت قابل استفاده مجدد** است. حالا به‌جای متغیرهای سراسری، هر نمونه از کلاس مجموعه‌های مستقل خودش را دارد.

## ۱. تعریف کلاس

```python
class ComFruitManager(tk.Frame):
```

- کلاس از `tk.Frame` ارث‌بری می‌کند؛ یعنی خودش یک Frame است و می‌تواند داخل هر پنجره یا Frame دیگری قرار بگیرد.
- این ویژگی باعث می‌شود کامپوننت **قابل استفاده مجدد** باشد: می‌توان چند نمونه از آن را در یک پنجره کنار هم قرار داد.

---

## ۲. سازنده `init` (در واقع `__init__`)

```python
def init(self, parent, **kwargs):
    super().init(parent, **kwargs)
    self.available_fruits = set()
    self.sold_fruits = set()
    self._build_ui()
```

نکته مهم: در کد شما `init` نوشته شده، اما در پایتون صحیح آن `__init__` است (دو زیرخط قبل و دو زیرخط بعد). به احتمال زیاد هنگام کپی، زیرخط‌ها حذف شده‌اند. من فرض می‌کنم منظور `__init__` بوده است.

مراحل سازنده:

1. `super().__init__(parent, **kwargs)`: فراخوانی سازنده کلاس پدر (`tk.Frame`) با والد و تنظیمات.
2. `self.available_fruits = set()`: مجموعه موجودی **مربوط به همین نمونه** (نه سراسری).
3. `self.sold_fruits = set()`: مجموعه فروخته‌شده‌ها **مربوط به همین نمونه**.
4. `self._build_ui()`: ساخت رابط کاربری داخلی.

تفاوت کلیدی با نسخه اول: حالا مجموعه‌ها **متغیرهای نمونه (instance variables)** هستند، نه سراسری. پس هر نمونه از کامپوننت مجموعه مستقل خودش را دارد.

---

## ۳. متد `_build_ui` (ساخت رابط کاربری)

```python
def _build_ui(self):
    self.button_frame = tk.Frame(self, bg="#34495e", width=260)
    self.button_frame.pack(side=tk.LEFT, fill=tk.Y)
    self.button_frame.pack_propagate(False)
    ...
```

این متد تمام ویجت‌های داخلی را می‌سازد. تفاوت‌های اصلی با نسخه اول:

- همه ویجت‌ها با `self.` ذخیره می‌شوند تا در متدهای دیگر قابل دسترسی باشند.
- والد ویجت‌ها `self` است (خود کامپوننت)، نه `root`.
- به‌جای تعریف دستی هر دکمه، از یک **لیست** و **حلقه** استفاده شده:

```python
buttons = [
    ("۱. ثبت میوه جدید",   "#27ae60", self._add_fruit),
    ("۲. فروش میوه",        "#e74c3c", self._sell_fruit),
    ("۳. نمایش موجود",      "#3498db", self._show_available),
    ("۴. نمایش فروخته‌شده", "#3498db", self._show_sold),
    ("۵. نمایش فروش‌نرفته", "#3498db", self._show_unsold),
    ("۶. نمایش همه",        "#3498db", self._show_all),
    ("۷. خروج",             "#7f8c8d", self._exit_app),
]

for text, color, command in buttons:
    btn = tk.Button(self.button_frame, text=text, bg=color, fg="white", command=command, **btn_style)
    btn.pack(pady=3)
```

این الگو (لیست + حلقه) کد را کوتاه‌تر و خواناتر می‌کند. هر عنصر لیست یک تاپل `(متن، رنگ، تابع)` است.

---

## ۴. متدهای کمکی

### `_show_output`

```python
def _show_output(self, message):
    self.output_text.delete("1.0", tk.END)
    self.output_text.insert(tk.END, message)
```

مثل نسخه اول، اما با `self.output_text`.

### `_take_input`

```python
def _take_input(self):
    fruit = self.entry.get().strip()
    self.entry.delete(0, tk.END)
    return fruit
```

این متد کمکی جدید است: متن ورودی را می‌خواند، کادر را پاک می‌کند و مقدار را برمی‌گرداند. این کار **تکرار کد** را در `_add_fruit` و `_sell_fruit` کاهش می‌دهد.

---

## ۵. متدهای عملیات اصلی

### `_add_fruit`

```python
def _add_fruit(self):
    fruit = self._take_input()
    if not fruit:
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
        return
    self.available_fruits.add(fruit)
    self._show_output(f" میوه «{fruit}» ثبت شد.\n\nموجودی: {self.available_fruits}")
```

مثل نسخه اول، اما با `self.available_fruits` و استفاده از `_take_input`.

### `_sell_fruit`

```python
def _sell_fruit(self):
    fruit = self._take_input()
    if not fruit:
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
        return
    if fruit in self.available_fruits:
        self.available_fruits.remove(fruit)
        self.sold_fruits.add(fruit)
        self._show_output(f" میوه «{fruit}» فروخته شد.\n\nموجودی: {self.available_fruits}\nفروخته‌شده‌ها: {self.sold_fruits}")
    else:
        messagebox.showerror("خطا", f"میوه «{fruit}» در انبار موجود نیست!")
```

منطق همان است، اما با متغیرهای نمونه.

### متدهای نمایش

```python
def _show_available(self):
    self._show_output(f" میوه‌های موجود:\n{self.available_fruits}")

def _show_sold(self):
    self._show_output(f" میوه‌های فروخته‌شده:\n{self.sold_fruits}")

def _show_unsold(self):
    unsold = self.available_fruits - self.sold_fruits
    self._show_output(f" میوه‌های فروش‌نرفته (تفاضل):\n{unsold}")

def _show_all(self):
    all_fruits = self.available_fruits | self.sold_fruits
    self._show_output(f" همه میوه‌ها (اجتماع):\n{all_fruits}")
```

همان عملیات مجموعه‌ها (تفاضل `-` و اجتماع `|`) اما روی مجموعه‌های نمونه.

### `_exit_app`

```python
def _exit_app(self):
    self.winfo_toplevel().destroy()
```

- `winfo_toplevel()`: پنجره سطح بالا (top-level) که کامپوننت در آن قرار دارد را برمی‌گرداند.
- `destroy()`: آن پنجره را می‌بندد.

چرا `self.winfo_toplevel()` و نه `root.destroy()`؟ چون کامپوننت نمی‌داند والد اصلی‌اش چیست. با `winfo_toplevel` پنجره اصلی را پیدا می‌کند و می‌بندد. این باعث می‌شود کامپوننت **مستقل از والد** باشد.

---

## ۶. API عمومی کامپوننت

```python
def add(self, fruit):
    self.available_fruits.add(fruit)
    self._show_output(f" میوه «{fruit}» اضافه شد (از API).")

def get_available(self):
    return set(self.available_fruits)
```

این دو متد **عمومی** (بدون زیرخط ابتدایی) هستند و برای استفاده **از بیرون کامپوننت** طراحی شده‌اند:

- `add(fruit)`: افزودن میوه از کد بیرونی (مثلاً از `main` یا پنجره والد).
- `get_available()`: دریافت **کپی** از مجموعه موجودی.

نکته مهم: `get_available` یک **کپی** برمی‌گرداند (`set(...)`)، نه خود مجموعه را. این کار از تغییر ناخواسته مجموعه داخلی توسط کد بیرونی جلوگیری می‌کند (encapsulation).

---

# بخش سوم: استفاده از کامپوننت

## ۱. اجرای یک نمونه

```python
if name == "main":
    root = tk.Tk()
    root.title("مدیریت میوه — با کامپوننت")
    root.geometry("800x550")
    manager = ComFruitManager(root)
    manager.pack(fill=tk.BOTH, expand=True)
    root.mainloop()
```

نکته: در کد شما `if name == "main":` نوشته شده، اما صحیح آن `if __name__ == "__main__":` است (زیرخط‌ها حذف شده‌اند).

مراحل:

1. ساخت پنجره اصلی.
2. ساخت نمونه از کامپوننت با والد `root`.
3. `pack(fill=tk.BOTH, expand=True)`: کامپوننت تمام فضای پنجره را پر می‌کند.
4. `root.mainloop()`: اجرای حلقه رویدادها.

خط کامنت‌شده `# manager.add("سیب")` نشان می‌دهد که می‌توان از API کامپوننت از بیرون استفاده کرد.

---

## ۲. اجرای دو نمونه در یک پنجره

```python
root = tk.Tk()
root.geometry("800x550")

manager1 = ComFruitManager(root)
manager1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

manager2 = ComFruitManager(root)
manager2.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

root.mainloop()
```

این بخش **قدرت اصلی کامپوننت** را نشان می‌دهد:

- دو نمونه مستقل از `ComFruitManager` ساخته می‌شود.
- `manager1` در سمت چپ، `manager2` در سمت راست.
- هر کدام **مجموعه‌های مستقل خودش** را دارد (`self.available_fruits` و `self.sold_fruits` جداگانه).
- اگر در `manager1` میوه‌ای ثبت کنید، در `manager2` دیده نمی‌شود.

این دقیقاً همان تفاوت با نسخه اول است: در نسخه اول مجموعه‌ها سراسری بودند و همه توابع به یک مجموعه مشترک کار می‌کردند. در نسخه کلاسی، هر نمونه مجموعه خودش را دارد.

نکته: در این بخش `root` دوباره ساخته می‌شود. در یک فایل واقعی، باید این بخش را در یک `if __name__ == "__main__":` جداگانه یا بعد از بخش قبلی قرار داد. اگر هر دو بخش همزمان اجرا شوند، دو پنجره جداگانه باز می‌شود. در عمل باید یکی را انتخاب کنید.

---

# مقایسه دو نسخه

| ویژگی | نسخه رویه‌ای (بخش اول) | نسخه کلاسی (بخش دوم) |
|-------|------------------------|----------------------|
| داده‌ها | متغیر سراسری | متغیر نمونه (`self.`) |
| تعداد نمونه | فقط یکی | چند نمونه مستقل |
| قابلیت استفاده مجدد | ندارد | دارد (کامپوننت) |
| ساخت دکمه‌ها | دستی و تکراری | لیست + حلقه |
| خواندن ورودی | تکرار در هر تابع | متد کمکی `_take_input` |
| خروج | `root.destroy()` | `self.winfo_toplevel().destroy()` |
| API بیرونی | ندارد | `add()` و `get_available()` |
| کپسوله‌سازی | ندارد | متدهای خصوصی با `_` |

---

# خلاصه کلی

این فایل سه چیز را نشان می‌دهد:

1. **نسخه ساده و رویه‌ای**: یک پنجره با متغیرهای سراسری و توابع جداگانه. مناسب برای درک اولیه.

2. **نسخه شیءگرا با `ComFruitManager`**: همان برنامه اما به صورت یک **کامپوننت قابل استفاده مجدد** که از `tk.Frame` ارث‌بری می‌کند. هر نمونه مجموعه‌های مستقل خودش را دارد و می‌تواند در هر پنجره‌ای قرار بگیرد. متدهای خصوصی (`_`) منطق داخلی را پنهان می‌کنند و متدهای عمومی (`add`, `get_available`) رابط بیرونی را فراهم می‌کنند.

3. **نمونه‌های استفاده**: اجرای یک کامپوننت در یک پنجره، یا دو کامپوننت کنار هم با مجموعه‌های جداگانه.

مفاهیم کلیدی برنامه‌نویسی که در این فایل دیده می‌شود:

- **set** و عملگرهای `-` (تفاضل) و `|` (اجتماع)
- **وراثت** (`class ComFruitManager(tk.Frame)`)
- **کپسوله‌سازی** (متدهای خصوصی با `_` و کپی برگرداندن در `get_available`)
- **کامپوننت قابل استفاده مجدد** (چند نمونه مستقل)
- **جداسازی رابط کاربری از منطق** (متد `_build_ui` جدا از متدهای عملیات)
- **DRY** (Don't Repeat Yourself): استفاده از لیست دکمه‌ها و متد `_take_input` برای کاهش تکرار

نکته پایانی: در کد شما چند جای `__init__` و `__name__` به صورت `init` و `name` نوشته شده که احتمالاً هنگام کپی کردن زیرخط‌ها حذف شده‌اند. در اجرای واقعی باید به شکل صحیح `__init__` و `__name__ == "__main__"` باشند.
