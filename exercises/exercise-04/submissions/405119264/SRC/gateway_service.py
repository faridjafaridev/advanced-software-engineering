# وارد کردن Flask
from flask import Flask, jsonify, request

# وارد کردن requests برای فراخوانی سرویس‌های دیگر
import requests

# ساخت اپ Flask
app = Flask(name)

# آدرس سرویس‌های پایین‌دستی
INVENTORY_URL = 'http://localhost:5001'
SALES_URL = 'http://localhost:5002'

# ===== تابع کمکی برای گرفتن مجموعه از یک سرویس =====
def fetch_set(url):

    # تلاش برای ارسال درخواست GET
    try:

        # ارسال درخواست با timeout دو ثانیه
        response = requests.get(url, timeout=2)

        # خطا در صورت کد وضعیت ناموفق
        response.raise_for_status()

        # تبدیل لیست JSON به set
        return set(response.json())

    # اگر خطای شبکه رخ داد
    except requests.RequestException:

        # برگرداندن None به عنوان علامت خطا
        return None

# ===== صفحه اصلی: معرفی API =====
@app.route('/')
def index():

    # برگرداندن توضیحات API
    return jsonify({
        'service': 'gateway',
        'endpoints': {
            'POST /add': {'body': {'name': 'apple'}},
            'POST /sell': {'body': {'name': 'apple'}},
            'GET  /available': 'لیست موجود',
            'GET  /sold': 'لیست فروخته‌شده',
            'GET  /unsold': 'تفاضل: موجود منهای فروخته',
            'GET  /all': 'اجتماع: موجود | فروخته',
            'GET  /sold_only': 'فروخته‌شده‌هایی که الان در انبار نیستند'
        }
    })

# ===== افزودن میوه: فوروارد به Inventory =====
@app.route('/add', methods=['POST'])
def add():

    # گرفتن بدنه JSON از کلاینت
    data = request.get_json() or {}

    # فراخوانی REST سرویس انبار برای افزودن
    response = requests.post(f'{INVENTORY_URL}/fruits', json=data)

    # برگرداندن همان پاسخ و کد وضعیت
    return jsonify(response.json()), response.status_code

# ===== فروش میوه: فوروارد به Sales =====
@app.route('/sell', methods=['POST'])
def sell():

    # گرفتن بدنه JSON
    data = request.get_json() or {}

    # فراخوانی REST سرویس فروش
    response = requests.post(f'{SALES_URL}/sales', json=data)

    # برگرداندن همان پاسخ و کد وضعیت
    return jsonify(response.json()), response.status_code

# ===== نمایش موجود: فوروارد به Inventory =====
@app.route('/available')
def available():

    # گرفتن مجموعه موجود از سرویس انبار
    fruits = fetch_set(f'{INVENTORY_URL}/fruits')

    # اگر سرویس در دسترس نبود
    if fruits is None:
        return jsonify({'error': 'سرویس انبار در دسترس نیست'}), 503

    # برگرداندن به صورت لیست
    return jsonify({'available': sorted(fruits)})

# ===== نمایش فروخته‌شده: فوروارد به Sales =====
@app.route('/sold')
def sold():

    # گرفتن مجموعه فروخته‌شده از سرویس فروش
    fruits = fetch_set(f'{SALES_URL}/sales')

    # اگر سرویس در دسترس نبود
    if fruits is None:
        return jsonify({'error': 'سرویس فروش در دسترس نیست'}), 503

    # برگرداندن لیست
    return jsonify({'sold': sorted(fruits)})

# ===== تفاضل: موجود - فروخته =====
@app.route('/unsold')
def unsold():

    # گرفتن مجموعه موجود
    avail = fetch_set(f'{INVENTORY_URL}/fruits')

    # گرفتن مجموعه فروخته‌شده
    sold_set = fetch_set(f'{SALES_URL}/sales')

    # اگر هر کدام در دسترس نبودند
    if avail is None or sold_set is None:
        return jsonify({'error': 'یکی از سرویس‌ها در دسترس نیست'}), 503

    # اجرای عملگر تفاضل set
    result = avail - sold_set

    # برگرداندن نتیجه
    return jsonify({'unsold': sorted(result)})

# ===== اجتماع: موجود | فروخته =====
@app.route('/all')
def all_fruits():

    # گرفتن مجموعه موجود
    avail = fetch_set(f'{INVENTORY_URL}/fruits')

    # گرفتن مجموعه فروخته‌شده
    sold_set = fetch_set(f'{SALES_URL}/sales')

    # اگر سرویس‌ها در دسترس نبودند
    if avail is None or sold_set is None:
        return jsonify({'error': 'یکی از سرویس‌ها در دسترس نیست'}), 503

    # اجرای عملگر اجتماع set
    result = avail | sold_set

    # برگرداندن نتیجه
    return jsonify({'all': sorted(result)})

# ===== فروخته‌شده‌های خارج از انبار (سرویس مکمل) =====
@app.route('/sold_only')
def sold_only():

    # گرفتن مجموعه‌ها
    avail = fetch_set(f'{INVENTORY_URL}/fruits')
    sold_set = fetch_set(f'{SALES_URL}/sales')

    # بررسی دسترسی
    if avail is None or sold_set is None:
        return jsonify({'error': 'یکی از سرویس‌ها در دسترس نیست'}), 503

    # فروخته‌شده‌ها منهای موجودها
    result = sold_set - avail

    # برگرداندن نتیجه
    return jsonify({'sold_only': sorted(result)})

# اجرای سرویس روی پورت 5000
if name == 'main':
    app.run(port=5000, debug=True, use_reloader=False)