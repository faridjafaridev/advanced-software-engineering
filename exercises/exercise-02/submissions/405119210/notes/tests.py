import json

from django.test import TestCase
from django.urls import reverse

from .models import Note


class NotesApiTests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(title='خرید کتاب', body='کتاب جنگو')

    def test_home(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)
        self.assertIn('message', resp.json())

    def test_get_and_create_notes(self):
        resp = self.client.get(reverse('notes_view'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()['notes']), 1)

        bad_resp = self.client.post(
            reverse('notes_view'),
            data='{bad',
            content_type='application/json',
        )
        self.assertEqual(bad_resp.status_code, 400)

        empty_resp = self.client.post(
            reverse('notes_view'),
            data=json.dumps({'title': ''}),
            content_type='application/json',
        )
        self.assertEqual(empty_resp.status_code, 400)

        ok_resp = self.client.post(
            reverse('notes_view'),
            data=json.dumps({'title': 'تمرین دوم', 'body': 'وب‌سرویس ساده'}),
            content_type='application/json',
        )
        self.assertEqual(ok_resp.status_code, 201)
        self.assertEqual(Note.objects.count(), 2)

    def test_detail_and_delete_note(self):
        url = reverse('note_detail', args=[self.note.pk])

        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['title'], 'خرید کتاب')

        del_resp = self.client.delete(url)
        self.assertEqual(del_resp.status_code, 200)
        self.assertTrue(del_resp.json()['deleted'])
        self.assertEqual(Note.objects.count(), 0)

        not_found = self.client.get(reverse('note_detail', args=[999]))
        self.assertEqual(not_found.status_code, 404)
