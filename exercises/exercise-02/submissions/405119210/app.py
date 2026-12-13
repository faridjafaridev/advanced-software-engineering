import os
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'notes.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def home():
    return jsonify({'message': 'وب‌سرویس یادداشت‌ها با فلسک فعال است.'})


@app.route('/api/notes/')
def notes_view():
    conn = get_db()
    rows = conn.execute('SELECT id, title, body, created_at FROM notes ORDER BY id DESC').fetchall()
    conn.close()
    return jsonify({'notes': [dict(row) for row in rows]})


@app.route('/api/notes/add/')
def add_note():
    title = request.args.get('title', '').strip()
    if not title:
        return jsonify({'error': 'عنوان الزامی است.'}), 400

    body = request.args.get('body', '').strip()
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_db()
    cur = conn.execute(
        'INSERT INTO notes (title, body, created_at) VALUES (?, ?, ?)',
        (title, body, created_at),
    )
    note_id = cur.lastrowid
    conn.commit()
    conn.close()
    return jsonify({'id': note_id, 'title': title, 'body': body}), 201


@app.route('/api/notes/<int:pk>/')
def note_detail(pk):
    conn = get_db()
    row = conn.execute('SELECT id, title, body, created_at FROM notes WHERE id = ?', (pk,)).fetchone()
    conn.close()
    if not row:
        return jsonify({'error': 'یادداشت پیدا نشد.'}), 404
    return jsonify(dict(row))


@app.route('/api/notes/delete/<int:pk>/')
def delete_note(pk):
    conn = get_db()
    row = conn.execute('SELECT id FROM notes WHERE id = ?', (pk,)).fetchone()
    if not row:
        conn.close()
        return jsonify({'error': 'یادداشت پیدا نشد.'}), 404
    conn.execute('DELETE FROM notes WHERE id = ?', (pk,))
    conn.commit()
    conn.close()
    return jsonify({'deleted': True})


init_db()

if __name__ == '__main__':
    app.run(port=8000)
