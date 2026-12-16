from data_store import available_fruits, sold_fruits

# تابع اصلی سرویس گرافیکی
def run_gui():

    # وارد کردن tkinter داخل تابع تا در import اجرا نشود
    import tkinter as tk

    # وارد کردن پیام‌های هشدار
    from tkinter import messagebox

    # ساخت پنجره اصلی
    root = tk.Tk()

    # عنوان پنجره
    root.title("سرویس گرافیکی میوه")

    # اندازه پنجره
    root.geometry("800x550")

    # ===== Frame چپ (دکمه‌ها) =====
    button_frame = tk.Frame(root, bg="#34495e", width=260)
    button_frame.pack(side=tk.LEFT, fill=tk.Y)
    button_frame.pack_propagate(False)

    # برچسب عنوان
    tk.Label(button_frame, text=" فروشگاه میوه", bg="#34495e",
             fg="white", font=("Tahoma", 14, "bold")).pack(pady=15)

    # برچسب ورودی
    tk.Label(button_frame, text="نام میوه:", bg="#34495e",
             fg="white", font=("Tahoma", 10)).pack()

    # کادر ورودی
    entry = tk.Entry(button_frame, font=("Tahoma", 11), width=20, justify="center")
    entry.pack(pady=5)

    # ===== Frame راست (خروجی) =====
    output_frame = tk.Frame(root, bg="#ecf0f1", padx=15, pady=15)
    output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    tk.Label(output_frame, text=" نتیجه عملیات", bg="#ecf0f1",
             font=("Tahoma", 13, "bold")).pack(pady=5)

    # کادر متنی خروجی
    output_text = tk.Text(output_frame, font=("Tahoma", 11),
                          bg="white", bd=2, relief="groove", wrap="word")
    output_text.pack(fill=tk.BOTH, expand=True, pady=10)

    # پیام اولیه
    output_text.insert(tk.END, "به سرویس گرافیکی خوش آمدید!")

    # تابع کمکی نمایش خروجی
    def show(msg):
        output_text.delete("1.0", tk.END)
        output_text.insert(tk.END, msg)

    # ===== توابع دکمه‌ها =====

    # ثبت میوه
    def add_fruit():
        fruit = entry.get().strip()
        if not fruit:
            messagebox.showwarning("هشدار", "نام میوه را وارد کنید!")
            return
        available_fruits.add(fruit)
        entry.delete(0, tk.END)
        show(f" «{fruit}» ثبت شد.\n\nموجود: {available_fruits}")

    # فروش میوه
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

    # نمایش موجود
    def show_available():
        show(f" موجود:\n{available_fruits}")

    # نمایش فروخته‌شده
    def show_sold():
        show(f" فروخته‌شده:\n{sold_fruits}")

    # نمایش فروش‌نرفته (تفاضل)
    def show_unsold():
        show(f" فروش‌نرفته:\n{available_fruits - sold_fruits}")

    # نمایش همه (اجتماع)
    def show_all():
        show(f" همه:\n{available_fruits | sold_fruits}")

    # ===== دکمه‌ها =====
    style = {"width": 22, "font": ("Tahoma", 10), "pady": 4,
             "bd": 0, "cursor": "hand2"}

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


    # اجرای حلقه‌ی پنجره (تا زمانی که کاربر ببندد)
    root.mainloop()

# اجرای مستقیم برای تست جداگانه
if __name__ == "__main__":
    run_gui()
