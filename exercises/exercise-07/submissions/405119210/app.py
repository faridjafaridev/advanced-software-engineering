import os
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'booking.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.executescript('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            capacity INTEGER NOT NULL
        );
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id INTEGER NOT NULL,
            booker_name TEXT NOT NULL,
            date TEXT NOT NULL,
            slot TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (room_id) REFERENCES rooms(id)
        );
    ''')
    if conn.execute('SELECT COUNT(*) FROM rooms').fetchone()[0] == 0:
        conn.executemany(
            'INSERT INTO rooms (name, capacity) VALUES (?, ?)',
            [
                ('اتاق جلسات شماره ۱', 8),
                ('اتاق جلسات شماره ۲', 14),
                ('سالن سمینار', 40),
            ],
        )
    conn.commit()
    conn.close()


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'service': 'booking-service', 'status': 'ok'})


@app.route('/rooms', methods=['GET'])
def list_rooms():
    conn = get_db()
    rows = conn.execute('SELECT * FROM rooms ORDER BY id').fetchall()
    conn.close()
    return jsonify({'rooms': [dict(r) for r in rows]})


@app.route('/rooms', methods=['POST'])
def create_room():
    data = request.get_json(silent=True) or {}
    name = str(data.get('name', '')).strip()
    try:
        capacity = int(data.get('capacity', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'ظرفیت اتاق معتبر نیست.'}), 400

    if not name or capacity <= 0:
        return jsonify({'error': 'نام و ظرفیت مثبت اتاق الزامی است.'}), 400

    conn = get_db()
    cur = conn.execute('INSERT INTO rooms (name, capacity) VALUES (?, ?)', (name, capacity))
    room_id = cur.lastrowid
    conn.commit()
    row = conn.execute('SELECT * FROM rooms WHERE id = ?', (room_id,)).fetchone()
    conn.close()
    return jsonify(dict(row)), 201


@app.route('/bookings', methods=['GET'])
def list_bookings():
    room_id = request.args.get('room_id', '').strip()
    date = request.args.get('date', '').strip()

    sql = '''
        SELECT bookings.*, rooms.name AS room_name
        FROM bookings
        JOIN rooms ON bookings.room_id = rooms.id
        WHERE 1=1
    '''
    params = []
    if room_id.isdigit():
        sql += ' AND bookings.room_id = ?'
        params.append(int(room_id))
    if date:
        sql += ' AND bookings.date = ?'
        params.append(date)
    sql += ' ORDER BY bookings.id DESC'

    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return jsonify({'bookings': [dict(r) for r in rows]})


@app.route('/bookings/<int:booking_id>', methods=['GET'])
def get_booking(booking_id):
    conn = get_db()
    row = conn.execute(
        '''
        SELECT bookings.*, rooms.name AS room_name
        FROM bookings
        JOIN rooms ON bookings.room_id = rooms.id
        WHERE bookings.id = ?
        ''',
        (booking_id,),
    ).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'رزرو پیدا نشد.'}), 404
    return jsonify(dict(row))


@app.route('/bookings', methods=['POST'])
def create_booking():
    data = request.get_json(silent=True) or {}
    booker_name = str(data.get('booker_name', '')).strip()
    date = str(data.get('date', '')).strip()
    slot = str(data.get('slot', '')).strip()
    try:
        room_id = int(data.get('room_id', 0))
    except (ValueError, TypeError):
        return jsonify({'error': 'شناسه اتاق معتبر نیست.'}), 400

    if not booker_name or not date or not slot or room_id <= 0:
        return jsonify({'error': 'همه فیلدها شامل room_id، booker_name، date و slot الزامی هستند.'}), 400

    conn = get_db()
    room = conn.execute('SELECT * FROM rooms WHERE id = ?', (room_id,)).fetchone()
    if not room:
        conn.close()
        return jsonify({'error': 'اتاق مورد نظر پیدا نشد.'}), 404

    conflict = conn.execute(
        'SELECT id FROM bookings WHERE room_id = ? AND date = ? AND slot = ? AND status = ?',
        (room_id, date, slot, 'confirmed'),
    ).fetchone()
    if conflict:
        conn.close()
        return jsonify({'error': 'این اتاق در تاریخ و بازه زمانی انتخاب‌شده قبلاً رزرو شده است.'}), 409

    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cur = conn.execute(
        '''
        INSERT INTO bookings (room_id, booker_name, date, slot, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ''',
        (room_id, booker_name, date, slot, 'confirmed', created_at),
    )
    booking_id = cur.lastrowid
    conn.commit()
    row = conn.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    conn.close()
    return jsonify(dict(row)), 201


@app.route('/bookings/<int:booking_id>/cancel', methods=['PATCH'])
def cancel_booking(booking_id):
    conn = get_db()
    row = conn.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'رزرو پیدا نشد.'}), 404
    if row['status'] == 'cancelled':
        conn.close()
        return jsonify({'error': 'این رزرو قبلاً لغو شده است.'}), 400

    conn.execute('UPDATE bookings SET status = ? WHERE id = ?', ('cancelled', booking_id))
    conn.commit()
    updated = conn.execute('SELECT * FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    conn.close()
    return jsonify(dict(updated))


@app.route('/bookings/<int:booking_id>', methods=['DELETE'])
def delete_booking(booking_id):
    conn = get_db()
    row = conn.execute('SELECT id FROM bookings WHERE id = ?', (booking_id,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'رزرو پیدا نشد.'}), 404
    conn.execute('DELETE FROM bookings WHERE id = ?', (booking_id,))
    conn.commit()
    conn.close()
    return jsonify({'deleted': True, 'id': booking_id})


init_db()

if __name__ == '__main__':
    app.run(port=5000)
