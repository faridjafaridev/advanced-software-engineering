import os
import subprocess
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'order_service'))
from app import app


class Exercise5Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server_path = os.path.join(os.path.dirname(__file__), 'currency_service', 'server.js')
        cls.node_proc = subprocess.Popen(
            ['node', server_path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        time.sleep(0.6)

    @classmethod
    def tearDownClass(cls):
        cls.node_proc.terminate()
        cls.node_proc.wait(timeout=5)

    def setUp(self):
        self.client = app.test_client()

    def test_order_service_calls_node_service(self):
        r1 = self.client.get('/')
        self.assertEqual(r1.status_code, 200)

        r2 = self.client.get('/order?product=laptop&usd=100')
        self.assertEqual(r2.status_code, 200)
        data = r2.get_json()
        self.assertEqual(data['product'], 'laptop')
        self.assertEqual(data['total_toman'], 7000000)

        r3 = self.client.get('/order?product=laptop&usd=-5')
        self.assertEqual(r3.status_code, 400)


if __name__ == '__main__':
    unittest.main()
