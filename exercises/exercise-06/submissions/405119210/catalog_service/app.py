import os
import sqlite3
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'catalog.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            price INTEGER NOT NULL,
            stock INTEGER NOT NULL
        )
    ''')
    if conn.execute('SELECT COUNT(*) FROM books').fetchone()[0] == 0:
        conn.executemany(
            'INSERT INTO books (title, author, category, price, stock) VALUES (?, ?, ?, ?, ?)',
            [
                ('مهندسی نرم‌افزار پیشرفته', 'ایان سامرویل', 'نرم‌افزار', 450000, 10),
                ('معماری سرویس‌گرا', 'توماس ارل', 'معماری', 520000, 6),
                ('آموزش پایتون و فلسک', 'میگل گرینبرگ', 'برنامه‌نویسی', 380000, 12),
            ],
        )
    conn.commit()
    conn.close()


@app.route('/')
def home():
    return jsonify({'service': 'catalog-service', 'status': 'ok'})


@app.route('/books', methods=['GET'])
def list_books():
    category = request.args.get('category', '').strip()
    q = request.args.get('q', '').strip()
    sql = 'SELECT * FROM books WHERE 1=1'
    params = []
    if category:
        sql += ' AND category = ?'
        params.append(category)
    if q:
        sql += ' AND (title LIKE ? OR author LIKE ?)'
        params.extend([f'%{q}%', f'%{q}%'])
    sql += ' ORDER BY id'

    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return jsonify({'books': [dict(r) for r in rows]})


@app.route('/books', methods=['POST'])
def create_book():
    data = request.get_json(silent=True) or {}
    title = str(data.get('title', '')).strip()
    author = str(data.get('author', '')).strip()
    category = str(data.get('category', '')).strip()
    try:
        price = int(data.get('price', 0))
        stock = int(data.get('stock', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'مقدار قیمت یا موجودی معتبر نیست.'}), 400

    if not title or not author or not category or price <= 0 or stock < 0:
        return jsonify({'error': 'اطلاعات کتاب کامل نیست.'}), 400

    conn = get_db()
    cur = conn.execute(
        'INSERT INTO books (title, author, category, price, stock) VALUES (?, ?, ?, ?, ?)',
        (title, author, category, price, stock),
    )
    book_id = cur.lastrowid
    conn.commit()
    row = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    conn.close()
    return jsonify(dict(row)), 201


@app.route('/books/<int:book_id>', methods=['GET'])
def get_book(book_id):
    conn = get_db()
    row = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'کتاب پیدا نشد.'}), 404
    return jsonify(dict(row))


@app.route('/books/<int:book_id>/stock', methods=['PATCH'])
def update_stock(book_id):
    data = request.get_json(silent=True) or {}
    try:
        change = int(data.get('change', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'مقدار تغییر موجودی معتبر نیست.'}), 400

    conn = get_db()
    row = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'کتاب پیدا نشد.'}), 404

    new_stock = row['stock'] + change
    if new_stock < 0:
        conn.close()
        return jsonify({'error': 'موجودی انبار کافی نیست.'}), 409

    conn.execute('UPDATE books SET stock = ? WHERE id = ?', (new_stock, book_id))
    conn.commit()
    updated = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    conn.close()
    return jsonify(dict(updated))


init_db()

if __name__ == '__main__':
    app.run(port=5001)
