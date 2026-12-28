from flask import Flask, jsonify, request

app = Flask(__name__)

DISCOUNT_CODES = {
    'BOOK10': 10,
    'STUDENT20': 20,
}
TAX_PERCENT = 9


@app.route('/')
def home():
    return jsonify({'service': 'pricing-service', 'status': 'ok'})


@app.route('/discounts', methods=['GET'])
def list_discounts():
    return jsonify({'discounts': DISCOUNT_CODES, 'tax_percent': TAX_PERCENT})


@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json(silent=True) or {}
    items = data.get('items', [])
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({'error': 'لیست اقلام سفارش خالی است.'}), 400

    subtotal = 0
    for item in items:
        try:
            unit_price = int(item.get('unit_price', 0))
            quantity = int(item.get('quantity', 0))
        except (ValueError, TypeError):
            return jsonify({'error': 'قیمت یا تعداد نامعتبر است.'}), 400
        if unit_price <= 0 or quantity <= 0:
            return jsonify({'error': 'قیمت و تعداد باید مثبت باشند.'}), 400
        subtotal += unit_price * quantity

    code = str(data.get('discount_code', '')).strip().upper()
    discount_percent = DISCOUNT_CODES.get(code, 0)
    if code and discount_percent == 0:
        return jsonify({'error': 'کد تخفیف معتبر نیست.'}), 400

    discount_amount = round(subtotal * discount_percent / 100)
    after_discount = subtotal - discount_amount
    tax_amount = round(after_discount * TAX_PERCENT / 100)
    final_total = after_discount + tax_amount

    return jsonify({
        'subtotal': subtotal,
        'discount_code': code or None,
        'discount_percent': discount_percent,
        'discount_amount': discount_amount,
        'tax_percent': TAX_PERCENT,
        'tax_amount': tax_amount,
        'total_price': final_total,
    })


if __name__ == '__main__':
    app.run(port=5002)
