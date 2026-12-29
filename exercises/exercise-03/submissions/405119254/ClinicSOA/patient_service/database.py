from pathlib import Path
import sqlite3

def connect():
    db = sqlite3.connect(Path(__file__).with_name("data.db"), timeout=10)
    db.row_factory = sqlite3.Row
    return db
