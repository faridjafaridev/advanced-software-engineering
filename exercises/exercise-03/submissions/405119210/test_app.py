import unittest

from app import app
from calculator import calculate_discount, final_invoice


class Exercise3Tests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_component(self):
        self.assertEqual(calculate_discount(100000, 10), 10000)
        res = final_invoice(100000, 10, 9)
        self.assertEqual(res['discount'], 10000)
        self.assertEqual(res['tax'], 8100)
        self.assertEqual(res['total'], 98100)

    def test_flask_endpoints(self):
        r1 = self.client.get('/')
        self.assertEqual(r1.status_code, 200)

        r2 = self.client.get('/invoice?price=200000&discount=20&tax=10')
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.get_json()['total'], 176000)

        r3 = self.client.get('/invoice?price=-50')
        self.assertEqual(r3.status_code, 400)


if __name__ == '__main__':
    unittest.main()
