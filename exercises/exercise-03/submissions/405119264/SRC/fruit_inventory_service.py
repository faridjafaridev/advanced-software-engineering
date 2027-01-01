# ============= وارد کردن کتابخانه‌ها =============

# Flask: فریم‌ورک ساخت REST API
from flask import Flask, jsonify, request

# Flasgger: تولید خودکار مستندات Swagger
from flasgger import Swagger

# ============= راه‌اندازی اپلیکیشن =============

# ساخت نمونه‌ی Flask
app = Flask(name)

# پیکربندی Swagger برای مستندسازی خودکار
swagger_config = {
    "headers": [],
    "specs": [{
        "endpoint": "apispec",
        "route": "/apispec.json",
        "rule_filter": lambda rule: True,
        "model_filter": lambda tag: True,
    }],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/apidocs/"
}

# راه‌اندازی Swagger با پیکربندی بالا
swagger = Swagger(app, config=swagger_config)

# ============= ذخیره‌سازی داده =============

# مجموعه میوه‌های موجود در انبار (set)
available_fruits: set[str] = set()

# ============= Endpoints =============


@app.route('/health', methods=['GET'])
def health_check():
    """
    بررسی سلامت سرویس
    ---
    tags:
      - System
    responses:
      200:
        description: سرویس سالم است
        schema:
          type: object
          properties:
            status:
              type: string
              example: ok
            service:
              type: string
              example: fruit-inventory
    """
    # برگرداندن وضعیت سلامت سرویس
    return jsonify({
        'status': 'ok',
        'service': 'fruit-inventory'
    }), 200


@app.route('/fruits', methods=['GET'])
def list_fruits():
    """
    دریافت لیست تمام میوه‌های موجود در انبار
    ---
    tags:
      - Fruits
    responses:
      200:
        description: لیست میوه‌ها به همراه تعداد
        schema:
          type: object
          properties:
            count:
              type: integer
              example: 2
            fruits:
              type: array
              items:
                type: string
              example: ["apple", "banana"]
    """
    # برگرداندن مجموعه به صورت لیست مرتب‌شده
    return jsonify({
        'count': len(available_fruits),
        'fruits': sorted(available_fruits)
    }), 200


@app.route('/fruits', methods=['POST'])
def add_fruit():
    """
    افزودن میوه‌ی جدید به انبار
    ---
    tags:
      - Fruits
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
          properties:
            name:
              type: string
              example: apple
              description: نام میوه (یکتا در انبار)
    responses:
      201:
        description: میوه با موفقیت اضافه شد
        schema:
          type: object
          properties:
            message:
              type: string
            name:
            type: string
            available:
              type: array
              items:
                type: string
      400:
        description: ورودی نامعتبر (نام خالی)
        schema:
          type: object
          properties:
            error:
              type: string
    """
    # گرفتن بدنه JSON از درخواست (در صورت نبود، دیکشنری خالی)
    data = request.get_json(silent=True) or {}

    # استخراج نام و حذف فاصله‌های اضافی
    name = str(data.get('name', '')).strip()

    # اعتبارسنجی: نام نباید خالی باشد
    if not name:
        # برگرداندن خطای 400 (Bad Request)
        return jsonify({'error': 'نام میوه الزامی است'}), 400

    # ذخیره‌ی وضعیت قبلی برای تشخیص تکراری بودن
    was_present = name in available_fruits

    # افزودن به مجموعه (set تکراری ذخیره نمی‌کند)
    available_fruits.add(name)

    # ساخت پیام مناسب بر اساس تکراری بودن
    message = f'«{name}» از قبل موجود بود' if was_present else f'«{name}» اضافه شد'

    # برگرداندن پاسخ موفقیت با کد 201 (Created)
    return jsonify({
        'message': message,
        'name': name,
        'available': sorted(available_fruits)
    }), 201


@app.route('/fruits/<name>', methods=['GET'])
def get_fruit(name):
    """
    بررسی موجود بودن یک میوه‌ی خاص
    ---
    tags:
      - Fruits
    parameters:
      - in: path
        name: name
        required: true
        type: string
        description: نام میوه
        example: apple
    responses:
      200:
        description: وضعیت وجود میوه
        schema:
          type: object
          properties:
            name:
              type: string
            available:
              type: boolean
    """
    # بررسی عضویت با عملگر in
    exists = name in available_fruits

    # برگرداندن نتیجه
    return jsonify({
        'name': name,
        'available': exists
    }), 200


@app.route('/fruits/<name>', methods=['DELETE'])
def delete_fruit(name):
    """
    حذف یک میوه از انبار
    ---
    tags:
      - Fruits
    parameters:
      - in: path
        name: name
        required: true
        type: string
        description: نام میوه‌ی حذف‌شونده
    responses:
      200:
        description: میوه حذف شد
        schema:
          type: object
          properties:
            message:
              type: string
            available:
              type: array
              items:
                type: string
      404:
        description: میوه در انبار یافت نشد
        schema:
          type: object
          properties:
            error:
              type: string
    """
    # اگر میوه در انبار نبود
    if name not in available_fruits:
        # خطای 404 (Not Found)
        return jsonify({'error': f'«{name}» یافت نشد'}), 404

    # حذف میوه از مجموعه
    available_fruits.remove(name)

    # برگرداندن پیام موفقیت
    return jsonify({
        'message': f'«{name}» حذف شد',
        'available': sorted(available_fruits)
    }), 200


@app.route('/fruits/bulk', methods=['POST'])
def bulk_add():
    """
    افزودن گروهی میوه‌ها به انبار
    ---
    tags:
      - Fruits
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - names
          properties:
            names:
              type: array
              items:
                type: string
              example: ["apple", "banana", "orange"]
    responses:
      201:
        description: میوه‌ها اضافه شدند
        schema:
          type: object
          properties:
            added:
              type: array
              items:
                type: string
            skipped:
              type: array
              items:
                type: string
            available:
              type: array
              items:
                type: string
      400:
        description: ورودی نامعتبر
    """
    # گرفتن بدنه
    data = request.get_json(silent=True) or {}

    # استخراج لیست نام‌ها
    names = data.get('names', [])
    # اعتبارسنجی: باید لیست غیرخالی باشد
    if not isinstance(names, list) or not names:
        return jsonify({'error': 'لیست names الزامی است'}), 400

    # لیست میوه‌های جدید اضافه‌شده
    added = []

    # لیست میوه‌هایی که از قبل بودند
    skipped = []

    # حلقه روی نام‌ها
    for raw in names:

        # پاکسازی نام
        name = str(raw).strip()

        # نام خالی رد شود
        if not name:
            continue

        # اگر تکراری بود
        if name in available_fruits:
            skipped.append(name)
        else:
            # افزودن به set
            available_fruits.add(name)
            added.append(name)

    # برگرداندن گزارش
    return jsonify({
        'added': added,
        'skipped': skipped,
        'available': sorted(available_fruits)
    }), 201


@app.route('/fruits/statistics', methods=['GET'])
def statistics():
    """
    گزارش آماری از وضعیت انبار
    ---
    tags:
      - Statistics
    responses:
      200:
        description: آمار کلی انبار
        schema:
          type: object
          properties:
            total:
              type: integer
            empty:
              type: boolean
            fruits:
              type: array
              items:
                type: string
    """
    # ساخت گزارش
    return jsonify({
        'total': len(available_fruits),
        'empty': len(available_fruits) == 0,
        'fruits': sorted(available_fruits)
    }), 200


# ============= مدیریت خطاهای سراسری =============


@app.errorhandler(404)
def not_found(error):
    """پاسخ JSON برای مسیرهای ناموجود"""
    return jsonify({'error': 'مسیر یافت نشد'}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    """پاسخ JSON برای متدهای غیرمجاز"""
    return jsonify({'error': 'متد مجاز نیست'}), 405


@app.errorhandler(500)
def internal_error(error):
    """پاسخ JSON برای خطای داخلی سرور"""
    return jsonify({'error': 'خطای داخلی سرور'}), 500


# ============= اجرای سرویس =============

if name == 'main':
    # چاپ پیام راه‌اندازی
    print("🍏 Fruit Inventory Service")
    print("   ➜ URL : http://localhost:5001")
    print("   ➜ Docs: http://localhost:5001/apidocs")

    # اجرا روی پورت 5001
    app.run(host='0.0.0.0', port=5001, debug=True, use_reloader=False)