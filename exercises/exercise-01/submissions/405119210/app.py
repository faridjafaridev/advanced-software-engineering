import os
import sqlite3
from datetime import datetime
from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = 'shoestore-secret-key'
DB_PATH = os.path.join(os.path.dirname(__file__), 'store.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );
        CREATE TABLE IF NOT EXISTS shoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            price INTEGER NOT NULL,
            available_sizes TEXT NOT NULL DEFAULT '40,41,42,43',
            stock INTEGER NOT NULL DEFAULT 0,
            description TEXT DEFAULT '',
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL,
            total_price INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            shoe_id INTEGER NOT NULL,
            size TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price INTEGER NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (shoe_id) REFERENCES shoes(id)
        );
    ''')
    if conn.execute('SELECT COUNT(*) FROM categories').fetchone()[0] == 0:
        conn.executemany('INSERT INTO categories (name) VALUES (?)', [('ورزشی',), ('روزمره',), ('رسمی',)])
        sport_id = conn.execute("SELECT id FROM categories WHERE name='ورزشی'").fetchone()[0]
        casual_id = conn.execute("SELECT id FROM categories WHERE name='روزمره'").fetchone()[0]
        formal_id = conn.execute("SELECT id FROM categories WHERE name='رسمی'").fetchone()[0]
        conn.executemany(
            'INSERT INTO shoes (category_id, name, brand, price, available_sizes, stock, description) VALUES (?, ?, ?, ?, ?, ?, ?)',
            [
                (sport_id, 'نایک ایر زوم', 'Nike', 3500000, '40,41,42,43,44', 10, 'سبک و نرم، مناسب دویدن و باشگاه.'),
                (sport_id, 'آدیداس اولترابوست', 'Adidas', 4200000, '39,40,41,42,43', 8, 'مناسب پیاده‌روی طولانی و ورزش.'),
                (casual_id, 'ریبوک کلاسیک', 'Reebok', 2800000, '38,39,40,41,42', 12, 'راحت و ساده برای استفاده روزانه.'),
                (formal_id, 'کفش چرم آکسفورد', 'Clarks', 5100000, '41,42,43,44', 5, 'چرم مشکی، مناسب محل کار و مهمانی.'),
            ],
        )
    conn.commit()
    conn.close()


def parse_sizes(raw):
    return [s.strip() for s in raw.split(',') if s.strip()]


def build_cart_context():
    cart = session.get('cart', {})
    items = []
    total_price = 0
    total_count = 0
    conn = get_db()
    for key, qty in cart.items():
        if ':' not in key:
            continue
        shoe_id, size = key.split(':', 1)
        try:
            shoe = conn.execute('SELECT * FROM shoes WHERE id = ?', (int(shoe_id),)).fetchone()
            qty = int(qty)
        except (ValueError, TypeError):
            continue
        if not shoe or qty <= 0:
            continue
        subtotal = shoe['price'] * qty
        total_price += subtotal
        total_count += qty
        items.append({'key': key, 'shoe': shoe, 'size': size, 'quantity': qty, 'subtotal': subtotal})
    conn.close()
    return items, total_price, total_count


def get_shoe_cart_qty(cart, shoe_id, ignore_key=None):
    total = 0
    for key, qty in cart.items():
        if key == ignore_key:
            continue
        if key.startswith(f'{shoe_id}:'):
            try:
                total += int(qty)
            except (ValueError, TypeError):
                pass
    return total


@app.route('/')
def shoe_list():
    conn = get_db()
    categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
    selected_category = request.args.get('category', '').strip()
    query_text = request.args.get('q', '').strip()

    sql = '''
        SELECT shoes.*, categories.name AS category_name
        FROM shoes
        JOIN categories ON shoes.category_id = categories.id
        WHERE 1=1
    '''
    params = []
    if selected_category.isdigit():
        sql += ' AND shoes.category_id = ?'
        params.append(int(selected_category))
    if query_text:
        sql += ' AND (shoes.name LIKE ? OR shoes.brand LIKE ?)'
        params.extend([f'%{query_text}%', f'%{query_text}%'])
    sql += ' ORDER BY shoes.id DESC'

    shoes = conn.execute(sql, params).fetchall()
    conn.close()
    _, _, cart_count = build_cart_context()
    return render_template(
        'shoe_list.html',
        shoes=shoes,
        categories=categories,
        selected_category=selected_category,
        query=query_text,
        cart_count=cart_count,
    )


@app.route('/shoe/<int:pk>')
def shoe_detail(pk):
    conn = get_db()
    shoe = conn.execute(
        'SELECT shoes.*, categories.name AS category_name FROM shoes JOIN categories ON shoes.category_id = categories.id WHERE shoes.id = ?',
        (pk,),
    ).fetchone()
    conn.close()
    if not shoe:
        return 'کفش پیدا نشد.', 404
    _, _, cart_count = build_cart_context()
    return render_template('shoe_detail.html', shoe=shoe, sizes=parse_sizes(shoe['available_sizes']), cart_count=cart_count)


@app.route('/cart/add/<int:pk>', methods=['POST'])
def add_to_cart(pk):
    conn = get_db()
    shoe = conn.execute('SELECT * FROM shoes WHERE id = ?', (pk,)).fetchone()
    conn.close()
    if not shoe:
        return 'کفش پیدا نشد.', 404

    size = request.form.get('size', '').strip()
    try:
        quantity = int(request.form.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 0

    if size not in parse_sizes(shoe['available_sizes']):
        flash('سایز انتخاب شده معتبر نیست.')
        return redirect(url_for('shoe_detail', pk=pk))

    if quantity < 1:
        flash('تعداد باید حداقل ۱ جفت باشد.')
        return redirect(url_for('shoe_detail', pk=pk))

    cart = dict(session.get('cart', {}))
    key = f'{pk}:{size}'
    if get_shoe_cart_qty(cart, pk) + quantity > shoe['stock']:
        flash('به این تعداد موجودی نداریم.')
        return redirect(url_for('shoe_detail', pk=pk))

    cart[key] = int(cart.get(key, 0)) + quantity
    session['cart'] = cart
    flash(f'{shoe["name"]} (سایز {size}) به سبد خرید اضافه شد.')
    return redirect(url_for('cart_detail'))


@app.route('/cart')
def cart_detail():
    items, total_price, cart_count = build_cart_context()
    return render_template('cart.html', items=items, total_price=total_price, cart_count=cart_count)


@app.route('/cart/update/<key>', methods=['POST'])
def update_cart(key):
    cart = dict(session.get('cart', {}))
    if key not in cart:
        return redirect(url_for('cart_detail'))

    try:
        quantity = int(request.form.get('quantity', 1))
    except (ValueError, TypeError):
        flash('تعداد وارد شده درست نیست.')
        return redirect(url_for('cart_detail'))

    if quantity <= 0:
        cart.pop(key, None)
        session['cart'] = cart
        flash('کفش از سبد خرید حذف شد.')
        return redirect(url_for('cart_detail'))

    shoe_id = int(key.split(':', 1)[0])
    conn = get_db()
    shoe = conn.execute('SELECT * FROM shoes WHERE id = ?', (shoe_id,)).fetchone()
    conn.close()
    if not shoe:
        return 'کفش پیدا نشد.', 404

    if get_shoe_cart_qty(cart, shoe_id, ignore_key=key) + quantity > shoe['stock']:
        flash('به این تعداد موجودی نداریم.')
        return redirect(url_for('cart_detail'))

    cart[key] = quantity
    session['cart'] = cart
    flash('سبد خرید تغییر کرد.')
    return redirect(url_for('cart_detail'))


@app.route('/cart/remove/<key>', methods=['POST'])
def remove_from_cart(key):
    cart = dict(session.get('cart', {}))
    if key in cart:
        cart.pop(key)
        session['cart'] = cart
        flash('کفش از سبد خرید حذف شد.')
    return redirect(url_for('cart_detail'))


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    items, total_price, cart_count = build_cart_context()
    if not items:
        flash('سبد خرید شما خالی است.')
        return redirect(url_for('cart_detail'))

    if request.method == 'POST':
        customer_name = request.form.get('customer_name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        if not customer_name or not phone or not address:
            flash('لطفاً همه فیلدها را پر کنید.')
            return render_template('checkout.html', items=items, total_price=total_price, cart_count=cart_count)

        conn = get_db()
        needed_by_shoe = {}
        for item in items:
            sid = item['shoe']['id']
            needed_by_shoe[sid] = needed_by_shoe.get(sid, 0) + item['quantity']

        for sid, needed in needed_by_shoe.items():
            shoe = conn.execute('SELECT * FROM shoes WHERE id = ?', (sid,)).fetchone()
            if not shoe or shoe['stock'] < needed:
                conn.close()
                flash('موجودی یکی از کفش‌ها کافی نیست.')
                return redirect(url_for('cart_detail'))

        cur = conn.execute(
            'INSERT INTO orders (customer_name, phone, address, total_price, created_at) VALUES (?, ?, ?, ?, ?)',
            (customer_name, phone, address, total_price, datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
        )
        order_id = cur.lastrowid
        for item in items:
            conn.execute(
                'INSERT INTO order_items (order_id, shoe_id, size, quantity, price) VALUES (?, ?, ?, ?, ?)',
                (order_id, item['shoe']['id'], item['size'], item['quantity'], item['shoe']['price']),
            )
        for sid, needed in needed_by_shoe.items():
            conn.execute('UPDATE shoes SET stock = stock - ? WHERE id = ?', (needed, sid))
        conn.commit()
        conn.close()

        session['cart'] = {}
        return redirect(url_for('order_success', pk=order_id))

    return render_template('checkout.html', items=items, total_price=total_price, cart_count=cart_count)


@app.route('/order/<int:pk>')
def order_success(pk):
    conn = get_db()
    order = conn.execute('SELECT * FROM orders WHERE id = ?', (pk,)).fetchone()
    if not order:
        conn.close()
        return 'سفارش پیدا نشد.', 404
    order_items = conn.execute(
        'SELECT order_items.*, shoes.name AS shoe_name FROM order_items JOIN shoes ON order_items.shoe_id = shoes.id WHERE order_id = ?',
        (pk,),
    ).fetchall()
    conn.close()
    _, _, cart_count = build_cart_context()
    return render_template('order_success.html', order=order, order_items=order_items, cart_count=cart_count)


@app.route('/sell', methods=['GET', 'POST'])
def sell_shoe():
    conn = get_db()
    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        name = request.form.get('name', '').strip()
        brand = request.form.get('brand', '').strip()
        sizes = ','.join(parse_sizes(request.form.get('available_sizes', '')))
        description = request.form.get('description', '').strip()
        try:
            price = int(request.form.get('price', 0))
            stock = int(request.form.get('stock', 0))
        except (ValueError, TypeError):
            price, stock = -1, -1

        if not category_id.isdigit() or not name or not brand or not sizes or price <= 0 or stock < 0:
            flash('لطفاً اطلاعات کفش را به درستی وارد کنید.')
        else:
            conn.execute(
                'INSERT INTO shoes (category_id, name, brand, price, available_sizes, stock, description) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (int(category_id), name, brand, price, sizes, stock, description),
            )
            conn.commit()
            conn.close()
            flash(f'کفش "{name}" برای فروش ثبت شد.')
            return redirect(url_for('sell_shoe'))

    categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
    shoes = conn.execute(
        'SELECT shoes.*, categories.name AS category_name FROM shoes JOIN categories ON shoes.category_id = categories.id ORDER BY shoes.id DESC'
    ).fetchall()
    conn.close()
    _, _, cart_count = build_cart_context()
    return render_template('sell_shoe.html', categories=categories, shoes=shoes, cart_count=cart_count)


@app.route('/sell/edit/<int:pk>', methods=['GET', 'POST'])
def edit_shoe(pk):
    conn = get_db()
    shoe = conn.execute('SELECT * FROM shoes WHERE id = ?', (pk,)).fetchone()
    if not shoe:
        conn.close()
        return 'کفش پیدا نشد.', 404

    if request.method == 'POST':
        category_id = request.form.get('category_id', '').strip()
        name = request.form.get('name', '').strip()
        brand = request.form.get('brand', '').strip()
        sizes = ','.join(parse_sizes(request.form.get('available_sizes', '')))
        description = request.form.get('description', '').strip()
        try:
            price = int(request.form.get('price', 0))
            stock = int(request.form.get('stock', 0))
        except (ValueError, TypeError):
            price, stock = -1, -1

        if not category_id.isdigit() or not name or not brand or not sizes or price <= 0 or stock < 0:
            flash('لطفاً اطلاعات کفش را به درستی وارد کنید.')
        else:
            conn.execute(
                'UPDATE shoes SET category_id=?, name=?, brand=?, price=?, available_sizes=?, stock=?, description=? WHERE id=?',
                (int(category_id), name, brand, price, sizes, stock, description, pk),
            )
            conn.commit()
            conn.close()
            flash(f'مشخصات "{name}" ویرایش شد.')
            return redirect(url_for('sell_shoe'))

    categories = conn.execute('SELECT * FROM categories ORDER BY name').fetchall()
    conn.close()
    _, _, cart_count = build_cart_context()
    return render_template('edit_shoe.html', shoe=shoe, categories=categories, cart_count=cart_count)


@app.route('/sell/delete/<int:pk>', methods=['POST'])
def delete_shoe(pk):
    conn = get_db()
    shoe = conn.execute('SELECT * FROM shoes WHERE id = ?', (pk,)).fetchone()
    if not shoe:
        conn.close()
        return 'کفش پیدا نشد.', 404
    has_orders = conn.execute('SELECT COUNT(*) FROM order_items WHERE shoe_id = ?', (pk,)).fetchone()[0]
    if has_orders > 0:
        conn.close()
        flash('این کفش قبلا در سفارش‌ها ثبت شده و قابل حذف نیست.')
        return redirect(url_for('sell_shoe'))
    conn.execute('DELETE FROM shoes WHERE id = ?', (pk,))
    conn.commit()
    conn.close()
    flash(f'کفش "{shoe["name"]}" حذف شد.')
    return redirect(url_for('sell_shoe'))


@app.route('/sales')
def sales_list():
    conn = get_db()
    orders = conn.execute('SELECT * FROM orders ORDER BY id DESC').fetchall()
    total_revenue = sum(o['total_price'] for o in orders)
    order_details = []
    for o in orders:
        items = conn.execute(
            'SELECT order_items.*, shoes.name AS shoe_name FROM order_items JOIN shoes ON order_items.shoe_id = shoes.id WHERE order_id = ?',
            (o['id'],),
        ).fetchall()
        order_details.append({'order': o, 'items': items})
    conn.close()
    _, _, cart_count = build_cart_context()
    return render_template('sales_list.html', order_details=order_details, total_revenue=total_revenue, cart_count=cart_count)


init_db()

if __name__ == '__main__':
    app.run(port=8000)
