import os
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request
import requests

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'orders.db')
CATALOG_URL = os.environ.get('CATALOG_URL', 'http://127.0.0.1:5001')
PRICING_URL = os.environ.get('PRICING_URL', 'http://127.0.0.1:5002')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            book_id INTEGER NOT NULL,
            book_title TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            subtotal INTEGER NOT NULL,
            discount_amount INTEGER NOT NULL,
            tax_amount INTEGER NOT NULL,
            total_price INTEGER NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def home():
    return jsonify({'service': 'order-service', 'status': 'ok'})


@app.route('/orders', methods=['GET'])
def list_orders():
    conn = get_db()
    rows = conn.execute('SELECT * FROM orders ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify({'orders': [dict(r) for r in rows]})


@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    conn = get_db()
    row = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'سفارش پیدا نشد.'}), 404
    return jsonify(dict(row))


@app.route('/orders', methods=['POST'])
def create_order():
    data = request.get_json(silent=True) or {}
    customer_name = str(data.get('customer_name', '')).strip()
    discount_code = str(data.get('discount_code', '')).strip()
    try:
        book_id = int(data.get('book_id', 0))
        quantity = int(data.get('quantity', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'شناسه کتاب یا تعداد معتبر نیست.'}), 400

    if not customer_name or book_id <= 0 or quantity <= 0:
        return jsonify({'error': 'نام مشتری، شناسه کتاب و تعداد الزامی است.'}), 400

    try:
        book_resp = requests.get(f'{CATALOG_URL}/books/{book_id}', timeout=5)
    except requests.RequestException:
        return jsonify({'error': 'ارتباط با سرویس کاتالوگ برقرار نشد.'}), 502

    if book_resp.status_code != 200:
        return jsonify(book_resp.json()), book_resp.status_code

    book = book_resp.json()
    if book['stock'] < quantity:
        return jsonify({'error': 'موجودی کتاب در انبار کافی نیست.'}), 409

    try:
        price_resp = requests.post(
            f'{PRICING_URL}/calculate',
            json={
                'items': [{'unit_price': book['price'], 'quantity': quantity}],
                'discount_code': discount_code,
            },
            timeout=5,
        )
    except requests.RequestException:
        return jsonify({'error': 'ارتباط با سرویس قیمت‌گذاری برقرار نشد.'}), 502

    if price_resp.status_code != 200:
        return jsonify(price_resp.json()), price_resp.status_code

    pricing = price_resp.json()

    try:
        stock_resp = requests.patch(
            f'{CATALOG_URL}/books/{book_id}/stock',
            json={'change': -quantity},
            timeout=5,
        )
    except requests.RequestException:
        return jsonify({'error': 'بروزرسانی موجودی انبار انجام نشد.'}), 502

    if stock_resp.status_code != 200:
        return jsonify(stock_resp.json()), stock_resp.status_code

    conn = get_db()
    cur = conn.execute(
        '''
        INSERT INTO orders (
            customer_name, book_id, book_title, quantity,
            subtotal, discount_amount, tax_amount, total_price, status, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            customer_name,
            book_id,
            book['title'],
            quantity,
            pricing['subtotal'],
            pricing['discount_amount'],
            pricing['tax_amount'],
            pricing['total_price'],
            'confirmed',
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        ),
    )
    order_id = cur.lastrowid
    conn.commit()
    order_row = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    conn.close()

    return jsonify(dict(order_row)), 201


@app.route('/orders/<int:order_id>', methods=['DELETE'])
def cancel_order(order_id):
    conn = get_db()
    row = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'سفارش پیدا نشد.'}), 404

    if row['status'] == 'cancelled':
        conn.close()
        return jsonify({'error': 'این سفارش قبلا لغو شده است.'}), 400

    try:
        stock_resp = requests.patch(
            f'{CATALOG_URL}/books/{row["book_id"]}/stock',
            json={'change': row['quantity']},
            timeout=5,
        )
    except requests.RequestException:
        conn.close()
        return jsonify({'error': 'ارتباط با سرویس کاتالوگ برقرار نشد.'}), 502

    if stock_resp.status_code != 200:
        conn.close()
        return jsonify(stock_resp.json()), stock_resp.status_code

    conn.execute('UPDATE orders SET status = ? WHERE id = ?', ('cancelled', order_id))
    conn.commit()
    updated = conn.execute('SELECT * FROM orders WHERE id = ?', (order_id,)).fetchone()
    conn.close()
    return jsonify(dict(updated))


init_db()

if __name__ == '__main__':
    app.run(port=5003)
