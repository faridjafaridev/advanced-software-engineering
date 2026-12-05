import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Note


def home(request):
    return JsonResponse({'message': 'وب‌سرویس یادداشت‌ها فعال است.'})


@csrf_exempt
def notes_view(request):
    if request.method == 'GET':
        notes = list(Note.objects.values('id', 'title', 'body', 'created_at'))
        return JsonResponse({'notes': notes})

    if request.method == 'POST':
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'فرمت JSON معتبر نیست.'}, status=400)

        title = str(data.get('title', '')).strip()
        if not title:
            return JsonResponse({'error': 'عنوان الزامی است.'}, status=400)

        note = Note.objects.create(title=title, body=str(data.get('body', '')))
        return JsonResponse(
            {'id': note.id, 'title': note.title, 'body': note.body},
            status=201,
        )

    return JsonResponse({'error': 'روش مجاز نیست.'}, status=405)


@csrf_exempt
def note_detail(request, pk):
    try:
        note = Note.objects.get(pk=pk)
    except Note.DoesNotExist:
        return JsonResponse({'error': 'یادداشت پیدا نشد.'}, status=404)

    if request.method == 'GET':
        return JsonResponse({'id': note.id, 'title': note.title, 'body': note.body})

    if request.method == 'DELETE':
        note.delete()
        return JsonResponse({'deleted': True})

    return JsonResponse({'error': 'روش مجاز نیست.'}, status=405)
