import unittest

from app import app
from com_component import CalculatorCOM


class Exercise4Tests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_com_class_methods(self):
        comp = CalculatorCOM()
        self.assertEqual(comp.Add(10, 5), 15.0)
        self.assertEqual(comp.Multiply(4, 3), 12.0)
        self.assertEqual(comp.ApplyDiscount(100000, 10), 90000.0)
        self.assertEqual(comp.ApplyDiscount(-10, 10), -1)

    def test_flask_com_endpoint(self):
        r1 = self.client.get('/')
        self.assertEqual(r1.status_code, 200)

        r2 = self.client.get('/calc?op=add&a=12&b=8')
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.get_json()['result'], 20.0)

        r3 = self.client.get('/calc?op=discount&a=200000&b=25')
        self.assertEqual(r3.status_code, 200)
        self.assertEqual(r3.get_json()['result'], 150000.0)


if __name__ == '__main__':
    unittest.main()
