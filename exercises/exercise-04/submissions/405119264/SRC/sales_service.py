# وارد کردن Flask
from flask import Flask, jsonify, request

# وارد کردن requests برای صدا زدن سرویس انبار
import requests

# ساخت اپ Flask
app = Flask(name)

# مجموعه میوه‌های فروخته‌شده (set)
sold_fruits = set()

# آدرس سرویس انبار (ثابت می‌کنیم برای سادگی)
INVENTORY_URL = 'http://localhost:5001'

# ===== دریافت لیست میوه‌های فروخته‌شده =====
@app.route('/sales', methods=['GET'])
def list_sold():

    # برگرداندن مجموعه به صورت لیست JSON
    return jsonify(list(sold_fruits))

# ===== فروش یک میوه (همکاری با سرویس انبار) =====
@app.route('/sales', methods=['POST'])
def sell_fruit():

    # گرفتن بدنه JSON
    data = request.get_json() or {}

    # استخراج نام میوه
    fruit = data.get('name', '').strip()
    
    # اگر نام خالی بود
    if not fruit:
        return jsonify({'error': 'نام میوه الزامی است'}), 400

    # --- مرحله ۱: چک موجود بودن در انبار ---
    try:
        # فراخوانی REST سرویس انبار برای بررسی وجود میوه
        check = requests.get(f'{INVENTORY_URL}/fruits/{fruit}', timeout=2)
    except requests.RequestException:
        # اگر سرویس انبار در دسترس نبود، خطای 503
        return jsonify({'error': 'سرویس انبار در دسترس نیست'}), 503

    # اگر میوه در انبار نبود
    if not check.json().get('available'):
        return jsonify({'error': f'«{fruit}» در انبار نیست'}), 404

    # --- مرحله ۲: حذف میوه از انبار ---
    try:
        # فراخوانی DELETE روی سرویس انبار
        requests.delete(f'{INVENTORY_URL}/fruits/{fruit}', timeout=2)
    except requests.RequestException:
        return jsonify({'error': 'خطا در حذف از انبار'}), 503

    # --- مرحله ۳: افزودن به مجموعه فروخته‌شده‌ها ---
    sold_fruits.add(fruit)

    # برگرداندن پیام موفقیت با کد 201
    return jsonify({
        'message': f'«{fruit}» فروخته شد',
        'sold': list(sold_fruits)
    }), 201

# اجرای سرویس روی پورت 5002
if name == 'main':
    app.run(port=5002, debug=True, use_reloader=False)