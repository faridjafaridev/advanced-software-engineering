import os
import sys
import tempfile
import threading
import time
import unittest
import requests
from werkzeug.serving import make_server

BASE_DIR = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(BASE_DIR, 'catalog_service'))
import app as catalog_app

sys.path.pop(0)
sys.path.insert(0, os.path.join(BASE_DIR, 'pricing_service'))
sys.modules.pop('app', None)
import app as pricing_app

sys.path.pop(0)
sys.path.insert(0, os.path.join(BASE_DIR, 'order_service'))
sys.modules.pop('app', None)
import app as order_app


class ServerThread(threading.Thread):
    def __init__(self, flask_app, port):
        super().__init__(daemon=True)
        self.server = make_server('127.0.0.1', port, flask_app)

    def run(self):
        self.server.serve_forever()

    def shutdown(self):
        self.server.shutdown()


class BookstoreSoaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat_fd, cls.cat_db = tempfile.mkstemp(suffix='.db')
        cls.ord_fd, cls.ord_db = tempfile.mkstemp(suffix='.db')

        catalog_app.DB_PATH = cls.cat_db
        catalog_app.init_db()

        order_app.DB_PATH = cls.ord_db
        order_app.init_db()
        order_app.CATALOG_URL = 'http://127.0.0.1:5101'
        order_app.PRICING_URL = 'http://127.0.0.1:5102'

        cls.s1 = ServerThread(catalog_app.app, 5101)
        cls.s2 = ServerThread(pricing_app.app, 5102)
        cls.s3 = ServerThread(order_app.app, 5103)
        cls.s1.start()
        cls.s2.start()
        cls.s3.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.s3.shutdown()
        cls.s2.shutdown()
        cls.s1.shutdown()
        os.close(cls.cat_fd)
        os.close(cls.ord_fd)
        os.remove(cls.cat_db)
        os.remove(cls.ord_db)

    def test_catalog_and_pricing_services(self):
        r1 = requests.get('http://127.0.0.1:5101/books', timeout=5)
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(len(r1.json()['books']), 3)

        r2 = requests.post(
            'http://127.0.0.1:5101/books',
            json={
                'title': 'تست نرم‌افزار',
                'author': 'جان مایر',
                'category': 'نرم‌افزار',
                'price': 300000,
                'stock': 5,
            },
            timeout=5,
        )
        self.assertEqual(r2.status_code, 201)

        r3 = requests.post(
            'http://127.0.0.1:5102/calculate',
            json={
                'items': [{'unit_price': 100000, 'quantity': 2}],
                'discount_code': 'BOOK10',
            },
            timeout=5,
        )
        self.assertEqual(r3.status_code, 200)
        calc = r3.json()
        self.assertEqual(calc['subtotal'], 200000)
        self.assertEqual(calc['discount_amount'], 20000)
        self.assertEqual(calc['tax_amount'], 16200)
        self.assertEqual(calc['total_price'], 196200)

    def test_full_order_and_cancel_collaboration(self):
        before = requests.get('http://127.0.0.1:5101/books/1', timeout=5).json()
        initial_stock = before['stock']

        create_resp = requests.post(
            'http://127.0.0.1:5103/orders',
            json={
                'customer_name': 'مرتضی نبوی',
                'book_id': 1,
                'quantity': 2,
                'discount_code': 'STUDENT20',
            },
            timeout=5,
        )
        self.assertEqual(create_resp.status_code, 201)
        order = create_resp.json()
        self.assertEqual(order['status'], 'confirmed')
        self.assertEqual(order['subtotal'], 900000)
        self.assertEqual(order['discount_amount'], 180000)
        self.assertEqual(order['tax_amount'], 64800)
        self.assertEqual(order['total_price'], 784800)

        after_order = requests.get('http://127.0.0.1:5101/books/1', timeout=5).json()
        self.assertEqual(after_order['stock'], initial_stock - 2)

        cancel_resp = requests.delete(f'http://127.0.0.1:5103/orders/{order["id"]}', timeout=5)
        self.assertEqual(cancel_resp.status_code, 200)
        self.assertEqual(cancel_resp.json()['status'], 'cancelled')

        after_cancel = requests.get('http://127.0.0.1:5101/books/1', timeout=5).json()
        self.assertEqual(after_cancel['stock'], initial_stock)

        bad_order = requests.post(
            'http://127.0.0.1:5103/orders',
            json={'customer_name': 'علی', 'book_id': 1, 'quantity': 999},
            timeout=5,
        )
        self.assertEqual(bad_order.status_code, 409)


if __name__ == '__main__':
    unittest.main()
