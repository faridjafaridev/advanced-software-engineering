import os
import tempfile
import unittest

import app as booking_app


class BookingServiceTests(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        booking_app.DB_PATH = self.db_path
        booking_app.init_db()
        booking_app.app.config['TESTING'] = True
        self.client = booking_app.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        os.remove(self.db_path)

    def test_health_and_rooms(self):
        r1 = self.client.get('/health')
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.get_json()['status'], 'ok')

        r2 = self.client.get('/rooms')
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(len(r2.get_json()['rooms']), 3)

        r3 = self.client.post('/rooms', json={'name': 'اتاق کنفرانس', 'capacity': 20})
        self.assertEqual(r3.status_code, 201)
        self.assertEqual(r3.get_json()['name'], 'اتاق کنفرانس')

        r4 = self.client.post('/rooms', json={'name': '', 'capacity': 0})
        self.assertEqual(r4.status_code, 400)

    def test_booking_conflict_cancel_and_delete(self):
        r1 = self.client.post('/bookings', json={
            'room_id': 1,
            'booker_name': 'مرتضی نبوی',
            'date': '1405-10-08',
            'slot': '10:00-11:00',
        })
        self.assertEqual(r1.status_code, 201)
        booking_id = r1.get_json()['id']

        conflict = self.client.post('/bookings', json={
            'room_id': 1,
            'booker_name': 'علی رضایی',
            'date': '1405-10-08',
            'slot': '10:00-11:00',
        })
        self.assertEqual(conflict.status_code, 409)

        filtered = self.client.get('/bookings?room_id=1&date=1405-10-08')
        self.assertEqual(filtered.status_code, 200)
        self.assertEqual(len(filtered.get_json()['bookings']), 1)

        cancel = self.client.patch(f'/bookings/{booking_id}/cancel')
        self.assertEqual(cancel.status_code, 200)
        self.assertEqual(cancel.get_json()['status'], 'cancelled')

        rebook = self.client.post('/bookings', json={
            'room_id': 1,
            'booker_name': 'علی رضایی',
            'date': '1405-10-08',
            'slot': '10:00-11:00',
        })
        self.assertEqual(rebook.status_code, 201)

        deleted = self.client.delete(f'/bookings/{booking_id}')
        self.assertEqual(deleted.status_code, 200)

        missing = self.client.get(f'/bookings/{booking_id}')
        self.assertEqual(missing.status_code, 404)


if __name__ == '__main__':
    unittest.main()
