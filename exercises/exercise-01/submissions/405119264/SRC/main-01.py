# تعریف مجموعه‌ی خالی برای میوه‌های موجود در انبار
available_fruits = set()

# تعریف مجموعه‌ی خالی برای میوه‌های فروخته‌شده
sold_fruits = set()

# شروع حلقه بی‌نهایت برای نمایش منو تا زمان خروج کاربر
while True:

    # چاپ خط خالی برای خوانایی بهتر
    print("\n--- Fruits Manager Menu ---")

    # نمایش گزینه ثبت میوه جدید
    print("1. Create new fruits")

    # نمایش گزینه فروش میوه
    print("2. Sell fruits")

    # نمایش گزینه مشاهده میوه‌های موجود
    print("3. See all available fruits")

    # نمایش گزینه مشاهده میوه‌های فروخته‌شده
    print("4. See all selled fruits")

    # نمایش گزینه مشاهده میوه‌های فروش‌نرفته
    print("5. See all not selled fruits")

    # نمایش گزینه مشاهده همه میوه‌ها
    print("6. See all fruits")

    # نمایش گزینه خروج
    print("7. Exit")

    # دریافت انتخاب کاربر به صورت رشته
    choice = input("Choose: ")

    # اگر کاربر گزینه ۱ را انتخاب کرد (ثبت میوه)
    if choice == "1":

        # دریافت نام میوه از کاربر
        fruit = input("Enter fruits name: ")

        # اضافه کردن میوه به مجموعه میوه‌های موجود
        available_fruits.add(fruit)

        # نمایش پیام موفقیت ثبت
        print(f"Fruits '{fruit}' is recorded.")

    # اگر کاربر گزینه ۲ را انتخاب کرد (فروش میوه)
    elif choice == "2":

        # دریافت نام میوه‌ای که فروخته شده
        fruit = input("Selled fruits name: ")

        # بررسی اینکه میوه در مجموعه موجود وجود دارد یا نه
        if fruit in available_fruits:

            # حذف میوه از مجموعه موجود (چون فروخته شد)
            available_fruits.remove(fruit)

            # اضافه کردن میوه به مجموعه فروخته‌شده
            sold_fruits.add(fruit)

            # نمایش پیام موفقیت فروش
            print(f"Fruits '{fruit}' is selled.")

        # اگر میوه در انبار نبود
        else:

            # نمایش پیام خطا
            print("This fruit is not available in stock!")

    # اگر کاربر گزینه ۳ را انتخاب کرد
    elif choice == "3":

        # چاپ مجموعه میوه‌های موجود
        print("Available fruits:", available_fruits)

    # اگر کاربر گزینه ۴ را انتخاب کرد
    elif choice == "4":

        # چاپ مجموعه میوه‌های فروخته‌شده
        print("Fruits sold:", sold_fruits)

    # اگر کاربر گزینه ۵ را انتخاب کرد
    elif choice == "5":

        # محاسبه تفاضل دو مجموعه (میوه‌هایی که فروش نرفته‌اند)
        unsold = available_fruits - sold_fruits

        # چاپ میوه‌های فروش‌نرفته
        print("Unsold Fruits:", unsold)

    # اگر کاربر گزینه ۶ را انتخاب کرد
    elif choice == "6":

        # محاسبه اجتماع دو مجموعه (همه میوه‌ها بدون تکرار)
        all_fruits = available_fruits | sold_fruits

        # چاپ همه میوه‌ها
        print("All Fruits:", all_fruits)

    # اگر کاربر گزینه ۷ را انتخاب کرد
    elif choice == "7":

        # نمایش پیام خروج
        print("Exiting the program...")

        # شکستن حلقه و پایان برنامه
        break

    # اگر کاربر گزینه نامعتبر وارد کرد
    else:

        # نمایش پیام خطا
        print("Invalid selection! Please try again.")