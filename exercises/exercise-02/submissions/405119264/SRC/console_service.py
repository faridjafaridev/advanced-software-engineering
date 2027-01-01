from data_store import available_fruits, sold_fruits

# ===== توابع عملیات روی set (قابل فراخوانی از بیرون) =====

# تابع ثبت میوه‌ی جدید در مجموعه موجود
def add_fruit(available, fruit):

    # اضافه کردن میوه به مجموعه (set تکراری ذخیره نمی‌کند)
    available.add(fruit)

    # برگرداندن پیام موفقیت
    return f" میوه «{fruit}» ثبت شد."

# تابع فروش میوه
def sell_fruit(available, sold, fruit):

    # اگر میوه در انبار بود
    if fruit in available:

        # حذف از انبار
        available.remove(fruit)

        # اضافه به مجموعه فروخته‌شده
        sold.add(fruit)

        # برگرداندن پیام موفقیت
        return f" میوه «{fruit}» فروخته شد."

    # اگر موجود نبود
    return f" میوه «{fruit}» در انبار نیست."

# تابع برگرداندن مجموعه‌ی میوه‌های موجود
def get_available(available):
    return available

# تابع برگرداندن مجموعه‌ی میوه‌های فروخته‌شده
def get_sold(sold):
    return sold

# تابع محاسبه‌ی تفاضل (میوه‌های فروش‌نرفته)
def get_unsold(available, sold):
    return available - sold

# تابع محاسبه‌ی اجتماع (همه‌ی میوه‌ها)
def get_all(available, sold):
    return available | sold

# ===== تابع اصلی سرویس کنسولی =====
def run_console():

    # حلقه‌ی منو
    while True:

        # چاپ منو
        print("\n--- نسخه کنسولی ---")
        print("1. ثبت میوه")
        print("2. فروش میوه")
        print("3. نمایش موجود")
        print("4. نمایش فروخته‌شده")
        print("5. نمایش فروش‌نرفته")
        print("6. نمایش همه")
        print("7. بازگشت به منوی اصلی")

        # گرفتن انتخاب کاربر
        choice = input("انتخاب: ").strip()

        # ثبت میوه
        if choice == "1":
            fruit = input("نام میوه: ").strip()
            print(add_fruit(available_fruits, fruit))

        # فروش میوه
        elif choice == "2":
            fruit = input("نام میوه: ").strip()
            print(sell_fruit(available_fruits, sold_fruits, fruit))

        # نمایش موجود
        elif choice == "3":
            print(" موجود:", get_available(available_fruits))

        # نمایش فروخته‌شده
        elif choice == "4":
            print(" فروخته:", get_sold(sold_fruits))

        # نمایش فروش‌نرفته
        elif choice == "5":
            print(" فروش‌نرفته:", get_unsold(available_fruits, sold_fruits))

        # نمایش همه
        elif choice == "6":
            print(" همه:", get_all(available_fruits, sold_fruits))

        # خروج از سرویس کنسولی
        elif choice == "7":
            print("بازگشت به منوی اصلی...")
            return

        # گزینه نامعتبر
        else:
            print("انتخاب نامعتبر!")

# اجرای مستقیم برای تست جداگانه
if __name__ == "__main__":
    run_console()
