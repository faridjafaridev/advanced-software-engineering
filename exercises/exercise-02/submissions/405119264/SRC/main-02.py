# وارد کردن کتابخانه اصلی رابط گرافیکی
import tkinter as tk

# وارد کردن زیرماژول پیام‌های هشدار/خطا/اطلاع
from tkinter import messagebox

# ================== داده‌ها ==================

# مجموعه میوه‌های موجود در انبار
available_fruits = set()

# مجموعه میوه‌های فروخته‌شده
sold_fruits = set()

# ================== توابع عملیات ==================

# تابع کمکی برای چاپ پیام در کادر خروجی
def show_output(message):

    # پاک کردن کل متن قبلی از کادر خروجی
    output_text.delete("1.0", tk.END)

    # نوشتن پیام جدید در کادر خروجی
    output_text.insert(tk.END, message)

# تابع ثبت میوه جدید
def add_fruit():

    # گرفتن متن واردشده در ورودی و حذف فاصله‌های اضافی
    fruit = entry.get().strip()

    # اگر ورودی خالی بود
    if not fruit:

        # نمایش پیام هشدار به کاربر
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")

        # خروج از تابع
        return

    # اضافه کردن میوه به مجموعه موجود (set تکراری ذخیره نمی‌کند)
    available_fruits.add(fruit)

    # خالی کردن کادر ورودی
    entry.delete(0, tk.END)

    # نمایش پیام موفقیت و وضعیت جدید در کادر خروجی
    show_output(f" میوه «{fruit}» با موفقیت ثبت شد.\n\nموجودی فعلی: {available_fruits}")

# تابع فروش میوه
def sell_fruit():

    # گرفتن نام میوه از کاربر
    fruit = entry.get().strip()

    # اگر ورودی خالی بود
    if not fruit:

        # نمایش هشدار
        messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")

        # خروج از تابع
        return

    # بررسی اینکه میوه در انبار موجود است یا نه
    if fruit in available_fruits:

        # حذف میوه از مجموعه موجود
        available_fruits.remove(fruit)

        # اضافه کردن میوه به مجموعه فروخته‌شده‌ها
        sold_fruits.add(fruit)

        # خالی کردن ورودی
        entry.delete(0, tk.END)

        # نمایش پیام موفقیت همراه با وضعیت جدید
        show_output(f" میوه «{fruit}» فروخته شد.\n\nموجودی: {available_fruits}\nفروخته‌شده‌ها: {sold_fruits}")

    else:

        # اگر میوه در انبار نبود، پیام خطا
        messagebox.showerror("خطا", f"میوه «{fruit}» در انبار موجود نیست!")

# تابع نمایش میوه‌های موجود
def show_available():

    # چاپ مجموعه موجود در کادر خروجی
    show_output(f" میوه‌های موجود:\n{available_fruits}")

# تابع نمایش میوه‌های فروخته‌شده
def show_sold():

    # چاپ مجموعه فروخته‌شده
    show_output(f" میوه‌های فروخته‌شده:\n{sold_fruits}")

# تابع نمایش میوه‌های فروش‌نرفته (تفاضل مجموعه‌ها)
def show_unsold():

    # محاسبه تفاضل دو مجموعه با عملگر -
    unsold = available_fruits - sold_fruits

    # چاپ نتیجه
    show_output(f" میوه‌های فروش‌نرفته (تفاضل):\n{unsold}")

# تابع نمایش همه میوه‌ها (اجتماع مجموعه‌ها)
def show_all():

    # محاسبه اجتماع دو مجموعه با عملگر |
    all_fruits = available_fruits | sold_fruits

    # چاپ نتیجه
    show_output(f" همه میوه‌ها (اجتماع):\n{all_fruits}")

# ================== پنجره اصلی ==================

# ساخت پنجره اصلی
root = tk.Tk()

# تعیین عنوان پنجره
root.title("مدیریت ثبت و فروش میوه")

# تعیین اندازه اولیه پنجره
root.geometry("800x550")

# ================== Frame سمت چپ (دکمه‌ها) ==================

# ساخت Frame دکمه‌ها با رنگ پس‌زمینه تیره
button_frame = tk.Frame(root, bg="#34495e", width=260)

# چسباندن Frame به سمت چپ پنجره و کشیدن در ارتفاع کامل
button_frame.pack(side=tk.LEFT, fill=tk.Y)

# جلوگیری از تغییر اندازه Frame بر اساس محتوای داخلی
button_frame.pack_propagate(False)

# برچسب عنوان فروشگاه بالای دکمه‌ها
title_label = tk.Label(button_frame, text=" فروشگاه میوه", bg="#34495e", fg="white", font=("Tahoma", 14, "bold"))

# قرار دادن برچسب در Frame
title_label.pack(pady=15)

# برچسب «نام میوه» بالای کادر ورودی
entry_label = tk.Label(button_frame, text="نام میوه:", bg="#34495e", fg="white", font=("Tahoma", 10))

# قرار دادن برچسب
entry_label.pack()

# ساخت کادر ورودی متن برای نام میوه
entry = tk.Entry(button_frame, font=("Tahoma", 11), width=20, justify="center")

# قرار دادن کادر ورودی
entry.pack(pady=5)

# دیکشنری تنظیمات مشترک دکمه‌ها برای جلوگیری از تکرار کد
btn_style = {"width": 22, "font": ("Tahoma", 10), "pady": 4, "bd": 0, "cursor": "hand2"}
# دکمه ثبت میوه (گزینه ۱)
btn1 = tk.Button(button_frame, text="۱. ثبت میوه جدید", bg="#27ae60", fg="white", command=add_fruit, **btn_style)

# قرار دادن دکمه در Frame
btn1.pack(pady=3)

# دکمه فروش میوه (گزینه ۲)
btn2 = tk.Button(button_frame, text="۲. فروش میوه", bg="#e74c3c", fg="white", command=sell_fruit, **btn_style)

# قرار دادن دکمه
btn2.pack(pady=3)

# دکمه نمایش موجود (گزینه ۳)
btn3 = tk.Button(button_frame, text="۳. نمایش موجود", bg="#3498db", fg="white", command=show_available, **btn_style)

# قرار دادن دکمه
btn3.pack(pady=3)

# دکمه نمایش فروخته‌شده (گزینه ۴)
btn4 = tk.Button(button_frame, text="۴. نمایش فروخته‌شده", bg="#3498db", fg="white", command=show_sold, **btn_style)

# قرار دادن دکمه
btn4.pack(pady=3)

# دکمه نمایش فروش‌نرفته (گزینه ۵)
btn5 = tk.Button(button_frame, text="۵. نمایش فروش‌نرفته", bg="#3498db", fg="white", command=show_unsold, **btn_style)

# قرار دادن دکمه
btn5.pack(pady=3)

# دکمه نمایش همه (گزینه ۶)
btn6 = tk.Button(button_frame, text="۶. نمایش همه", bg="#3498db", fg="white", command=show_all, **btn_style)

# قرار دادن دکمه
btn6.pack(pady=3)

# دکمه خروج (گزینه ۷) که پنجره را می‌بندد
btn7 = tk.Button(button_frame, text="۷. خروج", bg="#7f8c8d", fg="white", command=root.destroy, **btn_style)

# قرار دادن دکمه
btn7.pack(pady=20)

# ================== Frame سمت راست (خروجی) ==================

# ساخت Frame خروجی با رنگ روشن و حاشیه داخلی
output_frame = tk.Frame(root, bg="#ecf0f1", padx=15, pady=15)

# چسباندن Frame به سمت راست و کشیدن تا پر شدن کامل فضا
output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

# برچسب عنوان کادر خروجی
output_title = tk.Label(output_frame, text=" نتیجه عملیات", bg="#ecf0f1", font=("Tahoma", 13, "bold"))

# قرار دادن برچسب
output_title.pack(pady=5)

# ساخت کادر متنی چندخطی برای نمایش خروجی
output_text = tk.Text(output_frame, font=("Tahoma", 11), bg="white", bd=2, relief="groove", wrap="word")

# قرار دادن کادر متنی با کشش برای پر کردن فضا
output_text.pack(fill=tk.BOTH, expand=True, pady=10)

# پیام خوش‌آمدگویی اولیه
welcome = "به برنامه مدیریت میوه خوش آمدید!\n\nاز منوی سمت چپ استفاده کنید."

# نوشتن پیام خوش‌آمد در کادر خروجی
output_text.insert(tk.END, welcome)

# ================== شروع برنامه ==================

# اجرای حلقه اصلی برنامه (نمایش پنجره و واکنش به رویدادها)
root.mainloop()
# وارد کردن کتابخانه رابط گرافیکی
import tkinter as tk

# وارد کردن زیرماژول پیام‌ها
from tkinter import messagebox


# ======================================================
# کامپوننت مدیریت میوه — قابل استفاده مجدد در هر پنجره
# ======================================================

# تعریف کلاس کامپوننت که از Frame ارث‌بری می‌کند
class ComFruitManager(tk.Frame):

    # سازنده کلاس؛ parent یعنی پنجره یا Frame والدی که کامپوننت داخلش قرار می‌گیرد
    def init(self, parent, **kwargs):

        # فراخوانی سازنده کلاس پدر (tk.Frame) با تنظیمات ارسالی
        super().init(parent, **kwargs)

        # مجموعه میوه‌های موجود — مربوط به همین نمونه از کامپوننت
        self.available_fruits = set()

        # مجموعه میوه‌های فروخته‌شده — مربوط به همین نمونه
        self.sold_fruits = set()

        # ساخت رابط کاربری داخلی کامپوننت
        self._build_ui()

    # ------------------ ساخت رابط کاربری ------------------

    # متد خصوصی برای ساخت تمام ویجت‌های داخلی
    def _build_ui(self):

        # ساخت Frame سمت چپ (منو و دکمه‌ها) داخل خود کامپوننت
        self.button_frame = tk.Frame(self, bg="#34495e", width=260)

        # چسباندن به سمت چپ و کشیدن در ارتفاع
        self.button_frame.pack(side=tk.LEFT, fill=tk.Y)

        # جلوگیری از تغییر عرض Frame با محتوا
        self.button_frame.pack_propagate(False)

        # برچسب عنوان بالای منو
        tk.Label(self.button_frame, text=" فروشگاه میوه",
                 bg="#34495e", fg="white",
                 font=("Tahoma", 14, "bold")).pack(pady=15)

        # برچسب «نام میوه»
        tk.Label(self.button_frame, text="نام میوه:",
                 bg="#34495e", fg="white",
                 font=("Tahoma", 10)).pack()

        # کادر ورودی نام میوه
        self.entry = tk.Entry(self.button_frame, font=("Tahoma", 11),
                              width=20, justify="center")

        # قرار دادن کادر ورودی
        self.entry.pack(pady=5)

        # تنظیمات ظاهری مشترک دکمه‌ها
        btn_style = {"width": 22, "font": ("Tahoma", 10),
                     "pady": 4, "bd": 0, "cursor": "hand2"}

        # لیست تعریف دکمه‌ها: (متن، رنگ، تابع اتصالی)
        buttons = [
            ("۱. ثبت میوه جدید",   "#27ae60", self._add_fruit),
            ("۲. فروش میوه",        "#e74c3c", self._sell_fruit),
            ("۳. نمایش موجود",      "#3498db", self._show_available),
            ("۴. نمایش فروخته‌شده", "#3498db", self._show_sold),
            ("۵. نمایش فروش‌نرفته", "#3498db", self._show_unsold),
            ("۶. نمایش همه",        "#3498db", self._show_all),
            ("۷. خروج",             "#7f8c8d", self._exit_app),
        ]

        # حلقه ساخت و چیدمان دکمه‌ها
        for text, color, command in buttons:

            # ساخت دکمه با متن، رنگ و تابع مربوطه
            btn = tk.Button(self.button_frame, text=text,
                            bg=color, fg="white",
                            command=command, **btn_style)

            # قرار دادن دکمه در Frame
            btn.pack(pady=3)

        # ساخت Frame سمت راست (خروجی)
        self.output_frame = tk.Frame(self, bg="#ecf0f1", padx=15, pady=15)

        # چسباندن به راست و کشیدن برای پر کردن فضا
        self.output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # برچسب عنوان کادر خروجی
        tk.Label(self.output_frame, text="📋 نتیجه عملیات",
                 bg="#ecf0f1",
                 font=("Tahoma", 13, "bold")).pack(pady=5)

        # کادر متنی چندخطی برای خروجی
        self.output_text = tk.Text(self.output_frame, font=("Tahoma", 11),
                                   bg="white", bd=2, relief="groove",
                                   wrap="word")

        # چیدمان کادر خروجی با کشش
        self.output_text.pack(fill=tk.BOTH, expand=True, pady=10)

        # پیام خوش‌آمد اولیه
        self._show_output("به برنامه مدیریت میوه خوش آمدید!\n\n"
                          "از منوی سمت چپ استفاده کنید.")

    # ------------------ متدهای کمکی ------------------

    # نوشتن پیام در کادر خروجی
    def _show_output(self, message):

        # پاک کردن متن قبلی
        self.output_text.delete("1.0", tk.END)
 # درج پیام جدید
        self.output_text.insert(tk.END, message)

    # خواندن و پاک کردن ورودی کاربر
    def _take_input(self):

        # گرفتن متن و حذف فاصله‌های اضافی
        fruit = self.entry.get().strip()

        # پاک کردن کادر ورودی برای ورودی بعدی
        self.entry.delete(0, tk.END)

        # برگرداندن مقدار
        return fruit

    # ------------------ عملیات اصلی (منطق set) ------------------

    # ثبت میوه جدید
    def _add_fruit(self):

        # دریافت نام میوه
        fruit = self._take_input()

        # اگر خالی بود هشدار بده
        if not fruit:
            messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
            return

        # افزودن به مجموعه موجود (set تکرار را ذخیره نمی‌کند)
        self.available_fruits.add(fruit)

        # نمایش نتیجه
        self._show_output(f" میوه «{fruit}» ثبت شد.\n\n"
                          f"موجودی: {self.available_fruits}")

    # فروش میوه
    def _sell_fruit(self):

        # دریافت نام میوه
        fruit = self._take_input()

        # اگر خالی بود هشدار
        if not fruit:
            messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
            return

        # بررسی موجود بودن با عملگر in
        if fruit in self.available_fruits:

            # حذف از انبار
            self.available_fruits.remove(fruit)

            # افزودن به فروخته‌شده‌ها
            self.sold_fruits.add(fruit)

            # نمایش موفقیت
            self._show_output(f" میوه «{fruit}» فروخته شد.\n\n"
                              f"موجودی: {self.available_fruits}\n"
                              f"فروخته‌شده‌ها: {self.sold_fruits}")

        else:

            # اگر نبود خطا بده
            messagebox.showerror("خطا", f"میوه «{fruit}» در انبار موجود نیست!")

    # نمایش موجود
    def _show_available(self):
        self._show_output(f" میوه‌های موجود:\n{self.available_fruits}")

    # نمایش فروخته‌شده
    def _show_sold(self):
        self._show_output(f" میوه‌های فروخته‌شده:\n{self.sold_fruits}")

    # نمایش فروش‌نرفته با عملگر تفاضل
    def _show_unsold(self):
        unsold = self.available_fruits - self.sold_fruits
        self._show_output(f" میوه‌های فروش‌نرفته (تفاضل):\n{unsold}")

    # نمایش همه با عملگر اجتماع
    def _show_all(self):
        all_fruits = self.available_fruits | self.sold_fruits
        self._show_output(f" همه میوه‌ها (اجتماع):\n{all_fruits}")

    # خروج از برنامه
    def _exit_app(self):

        # بستن پنجره اصلی
        self.winfo_toplevel().destroy()

    # ------------------ API عمومی کامپوننت ------------------

    # متد عمومی برای افزودن میوه از بیرون کامپوننت
    def add(self, fruit):

        # افزودن به مجموعه
        self.available_fruits.add(fruit)

        # بروزرسانی خروجی
        self._show_output(f" میوه «{fruit}» اضافه شد (از API).")

    # متد عمومی برای دریافت لیست موجودی
    def get_available(self):

        # برگرداندن یک کپی از مجموعه
        return set(self.available_fruits)


# ======================================================
# استفاده از کامپوننت در یک پنجره
# ======================================================

# اگر این فایل به‌صورت مستقیم اجرا شد
if name == "main":

    # ساخت پنجره اصلی
    root = tk.Tk()

    # عنوان پنجره
    root.title("مدیریت میوه — با کامپوننت")

    # اندازه پنجره
    root.geometry("800x550")

    # ساخت نمونه از کامپوننت و قرار دادنش در پنجره
    manager = ComFruitManager(root)

    # کشیدن کامپوننت برای پر کردن کل پنجره
    manager.pack(fill=tk.BOTH, expand=True)

    # [اختیاری] استفاده از API کامپوننت از بیرون
    # manager.add("سیب")

    # اجرای حلقه اصلی
    root.mainloop()
root = tk.Tk()
root.geometry("800x550")

# فروشگاه اول
manager1 = ComFruitManager(root)
manager1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# فروشگاه دوم (set جداگانه دارد!)
manager2 = ComFruitManager(root)
manager2.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

root.mainloop()