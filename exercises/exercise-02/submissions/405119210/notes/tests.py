import json

from django.test import TestCase
from django.urls import reverse

from .models import Note


class NotesApiTests(TestCase):
    def setUp(self):
        self.note1 = Note.objects.create(title='خرید نان', body='سنگک', is_done=False)
        self.note2 = Note.objects.create(title='تمرین جنگو', body='ارسال تمرین دوم', is_done=True)

    def test_index(self):
        resp = self.client.get(reverse('index'))
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['status'], 'ok')
        self.assertEqual(data['service'], 'notes-api')

        resp_post = self.client.post(reverse('index'))
        self.assertEqual(resp_post.status_code, 405)

    def test_list_and_filter_notes(self):
        resp = self.client.get(reverse('note_list'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()['count'], 2)

        resp_done = self.client.get(reverse('note_list'), {'done': 'true'})
        self.assertEqual(resp_done.status_code, 200)
        self.assertEqual(resp_done.json()['count'], 1)
        self.assertEqual(resp_done.json()['notes'][0]['id'], self.note2.pk)

        resp_undone = self.client.get(reverse('note_list'), {'done': 'false'})
        self.assertEqual(resp_undone.status_code, 200)
        self.assertEqual(resp_undone.json()['count'], 1)
        self.assertEqual(resp_undone.json()['notes'][0]['id'], self.note1.pk)

        resp_q = self.client.get(reverse('note_list'), {'q': 'جنگو'})
        self.assertEqual(resp_q.status_code, 200)
        self.assertEqual(resp_q.json()['count'], 1)

    def test_create_note_and_validation(self):
        resp_bad_json = self.client.post(
            reverse('note_list'),
            data='{bad',
            content_type='application/json',
        )
        self.assertEqual(resp_bad_json.status_code, 400)

        resp_no_title = self.client.post(
            reverse('note_list'),
            data=json.dumps({'title': '   ', 'body': 'test'}),
            content_type='application/json',
        )
        self.assertEqual(resp_no_title.status_code, 400)

        resp_ok = self.client.post(
            reverse('note_list'),
            data=json.dumps({'title': 'یادداشت جدید', 'body': 'متن نمونه', 'is_done': False}),
            content_type='application/json',
        )
        self.assertEqual(resp_ok.status_code, 201)
        created = resp_ok.json()
        self.assertEqual(created['title'], 'یادداشت جدید')
        self.assertEqual(Note.objects.count(), 3)

    def test_detail_update_and_delete_note(self):
        url = reverse('note_detail', args=[self.note1.pk])

        resp_get = self.client.get(url)
        self.assertEqual(resp_get.status_code, 200)
        self.assertEqual(resp_get.json()['title'], 'خرید نان')

        resp_patch = self.client.patch(
            url,
            data=json.dumps({'is_done': True}),
            content_type='application/json',
        )
        self.assertEqual(resp_patch.status_code, 200)
        self.assertTrue(resp_patch.json()['is_done'])
        self.assertEqual(resp_patch.json()['title'], 'خرید نان')

        resp_put = self.client.put(
            url,
            data=json.dumps({'title': 'خرید نان و پنیر', 'body': 'صبحانه', 'is_done': False}),
            content_type='application/json',
        )
        self.assertEqual(resp_put.status_code, 200)
        self.assertEqual(resp_put.json()['title'], 'خرید نان و پنیر')
        self.assertFalse(resp_put.json()['is_done'])

        resp_delete = self.client.delete(url)
        self.assertEqual(resp_delete.status_code, 200)
        self.assertTrue(resp_delete.json()['deleted'])
        self.assertFalse(Note.objects.filter(pk=self.note1.pk).exists())

        resp_404 = self.client.get(reverse('note_detail', args=[9999]))
        self.assertEqual(resp_404.status_code, 404)
