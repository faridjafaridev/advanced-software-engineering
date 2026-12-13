import os
import tempfile
import unittest

import app as notes_app


class NotesFlaskTests(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix='.db')
        notes_app.DB_PATH = self.db_path
        notes_app.init_db()
        notes_app.app.config['TESTING'] = True
        self.client = notes_app.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        os.remove(self.db_path)

    def test_home(self):
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('message', resp.get_json())

    def test_add_list_detail_delete_via_get(self):
        bad = self.client.get('/api/notes/add/?title=')
        self.assertEqual(bad.status_code, 400)

        created = self.client.get('/api/notes/add/?title=خرید%20کتاب&body=کتاب%20فلسک')
        self.assertEqual(created.status_code, 201)
        note_id = created.get_json()['id']

        listed = self.client.get('/api/notes/')
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.get_json()['notes']), 1)

        detail = self.client.get(f'/api/notes/{note_id}/')
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.get_json()['title'], 'خرید کتاب')

        deleted = self.client.get(f'/api/notes/delete/{note_id}/')
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.get_json()['deleted'])

        missing = self.client.get('/api/notes/delete/999/')
        self.assertEqual(missing.status_code, 404)


if __name__ == '__main__':
    unittest.main()
