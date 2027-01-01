# وارد کردن requests برای فراخوانی Gateway
import requests

# آدرس سرویس Gateway
GATEWAY = 'http://localhost:5000'

# ===== حلقه منوی کلاینت =====
def menu():

    # حلقه بی‌نهایت
    while True:

        # چاپ منو
        print("\n===== منوی کلاینت =====")
        print("1. ثبت میوه")
        print("2. فروش میوه")
        print("3. نمایش موجود")
        print("4. نمایش فروخته‌شده")
        print("5. نمایش فروش‌نرفته (تفاضل)")
        print("6. نمایش همه (اجتماع)")
        print("7. نمایش فروخته‌های خارج از انبار")
        print("8. خروج")

        # دریافت انتخاب
        choice = input("انتخاب: ").strip()

        # ثبت میوه
        if choice == '1':
            fruit = input("نام میوه: ").strip()
            r = requests.post(f'{GATEWAY}/add', json={'name': fruit})
            print(f"[{r.status_code}]", r.json())

        # فروش میوه
        elif choice == '2':
            fruit = input("نام میوه: ").strip()
            r = requests.post(f'{GATEWAY}/sell', json={'name': fruit})
            print(f"[{r.status_code}]", r.json())

        # نمایش موجود
        elif choice == '3':
            print(requests.get(f'{GATEWAY}/available').json())

        # نمایش فروخته‌شده
        elif choice == '4':
            print(requests.get(f'{GATEWAY}/sold').json())

        # نمایش فروش‌نرفته
        elif choice == '5':
            print(requests.get(f'{GATEWAY}/unsold').json())

        # نمایش همه
        elif choice == '6':
            print(requests.get(f'{GATEWAY}/all').json())

        # نمایش فروخته‌های خارج از انبار
        elif choice == '7':
            print(requests.get(f'{GATEWAY}/sold_only').json())

        # خروج
        elif choice == '8':
            print("خداحافظ! 👋")
            break

        # گزینه نامعتبر
        else:
            print("انتخاب نامعتبر!")

# اجرای کلاینت
if name == 'main':
    menu()