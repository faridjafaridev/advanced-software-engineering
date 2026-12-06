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

    def test_list_and_add_note_via_get(self):
        resp = self.client.get(reverse('notes_view'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()['notes']), 1)

        empty_resp = self.client.get(reverse('add_note'), {'title': ''})
        self.assertEqual(empty_resp.status_code, 400)

        ok_resp = self.client.get(
            reverse('add_note'),
            {'title': 'تمرین دوم', 'body': 'وب‌سرویس ساده'},
        )
        self.assertEqual(ok_resp.status_code, 201)
        self.assertEqual(ok_resp.json()['title'], 'تمرین دوم')
        self.assertEqual(Note.objects.count(), 2)

    def test_detail_and_delete_note_via_get(self):
        resp = self.client.get(reverse('note_detail', args=[self.note.pk]))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['title'], 'خرید کتاب')

        del_resp = self.client.get(reverse('delete_note', args=[self.note.pk]))
        self.assertEqual(del_resp.status_code, 200)
        self.assertTrue(del_resp.json()['deleted'])
        self.assertEqual(Note.objects.count(), 0)

        not_found = self.client.get(reverse('delete_note', args=[999]))
        self.assertEqual(not_found.status_code, 404)
