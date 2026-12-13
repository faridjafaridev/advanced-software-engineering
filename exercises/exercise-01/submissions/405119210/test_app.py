import os
import tempfile
import unittest

import app as store_app


class ShoeStoreFlaskTests(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        store_app.DB_PATH = self.db_path
        store_app.init_db()
        store_app.app.config['TESTING'] = True
        self.client = store_app.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        os.remove(self.db_path)

    def test_catalog_and_detail(self):
        r1 = self.client.get('/')
        self.assertEqual(r1.status_code, 200)
        self.assertIn('نایک ایر زوم', r1.get_data(as_text=True))

        r2 = self.client.get('/?q=Clarks')
        self.assertEqual(r2.status_code, 200)
        self.assertIn('کفش چرم آکسفورد', r2.get_data(as_text=True))

        r3 = self.client.get('/shoe/1')
        self.assertEqual(r3.status_code, 200)

        r4 = self.client.get('/shoe/9999')
        self.assertEqual(r4.status_code, 404)

    def test_cart_and_checkout(self):
        r1 = self.client.post('/cart/add/1', data={'size': '41', 'quantity': '2'}, follow_redirects=True)
        self.assertEqual(r1.status_code, 200)
        self.assertIn('نایک ایر زوم', r1.get_data(as_text=True))

        r2 = self.client.post('/checkout', data={
            'customer_name': 'محمد کریمی',
            'phone': '09121112233',
            'address': 'تهران، میدان انقلاب',
        }, follow_redirects=True)
        self.assertEqual(r2.status_code, 200)
        self.assertIn('محمد کریمی', r2.get_data(as_text=True))

        conn = store_app.get_db()
        stock = conn.execute('SELECT stock FROM shoes WHERE id = 1').fetchone()[0]
        conn.close()
        self.assertEqual(stock, 8)

    def test_sell_edit_delete_and_sales(self):
        r1 = self.client.post('/sell', data={
            'category_id': '1',
            'name': 'پوما رانر',
            'brand': 'Puma',
            'price': '2500000',
            'available_sizes': '40,41,42',
            'stock': '4',
            'description': 'کفش ورزشی',
        }, follow_redirects=True)
        self.assertEqual(r1.status_code, 200)
        self.assertIn('پوما رانر', r1.get_data(as_text=True))

        r2 = self.client.get('/sales')
        self.assertEqual(r2.status_code, 200)


if __name__ == '__main__':
    unittest.main()
