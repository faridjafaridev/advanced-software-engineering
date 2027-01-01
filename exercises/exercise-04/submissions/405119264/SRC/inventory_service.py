# وارد کردن Flask برای ساخت API
from flask import Flask, jsonify, request

# ساخت اپ Flask برای سرویس انبار
app = Flask(__name__)

# مجموعه میوه‌های موجود در انبار (set طبق خواسته استاد)
available_fruits = set()

# ===== دریافت لیست میوه‌های موجود =====
@app.route('/fruits', methods=['GET'])
def list_fruits():

    # برگرداندن مجموعه به صورت JSON (set قابل سریالایز نیست → list)
    return jsonify(list(available_fruits))

# ===== افزودن میوه جدید به انبار =====
@app.route('/fruits', methods=['POST'])
def add_fruit():

    # گرفتن بدنه JSON از درخواست
    data = request.get_json() or {}

    # استخراج نام میوه و حذف فاصله‌های اضافی
    fruit = data.get('name', '').strip()

    # اگر نام خالی بود
    if not fruit:

        # برگرداندن خطای 400 (Bad Request)
        return jsonify({'error': 'نام میوه الزامی است'}), 400

    # اضافه کردن میوه به مجموعه (set تکراری ذخیره نمی‌کند)
    available_fruits.add(fruit)

    # برگرداندن پیام موفقیت با کد 201 (Created)
    return jsonify({
        'message': f'«{fruit}» ثبت شد',
        'available': list(available_fruits)
    }), 201

# ===== بررسی موجود بودن یک میوه =====
@app.route('/fruits/<name>', methods=['GET'])
def check_fruit(name):

    # برگرداندن وضعیت وجود میوه در مجموعه
    return jsonify({'name': name, 'available': name in available_fruits})

# ===== حذف میوه از انبار (Sales این را صدا می‌زند) =====
@app.route('/fruits/<name>', methods=['DELETE'])
def remove_fruit(name):

    # اگر میوه در مجموعه هست
    if name in available_fruits:

        # حذف میوه از مجموعه
        available_fruits.remove(name)

        # برگرداندن پیام موفقیت
        return jsonify({'message': f'«{name}» از انبار حذف شد'})

    # اگر نبود، خطای 404
    return jsonify({'error': 'یافت نشد'}), 404

# اجرای سرویس روی پورت 5001
if __name__ == '__main__':
    app.run(port=5001, debug=True, use_reloader=False)
