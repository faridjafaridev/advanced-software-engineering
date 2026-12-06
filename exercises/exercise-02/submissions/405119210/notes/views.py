from django.http import JsonResponse

from .models import Note


def home(request):
    return JsonResponse({'message': 'وب‌سرویس یادداشت‌ها فعال است.'})


def notes_view(request):
    notes = list(Note.objects.values('id', 'title', 'body', 'created_at'))
    return JsonResponse({'notes': notes})


def add_note(request):
    title = request.GET.get('title', '').strip()
    if not title:
        return JsonResponse({'error': 'عنوان الزامی است.'}, status=400)

    body = request.GET.get('body', '').strip()
    note = Note.objects.create(title=title, body=body)
    return JsonResponse(
        {'id': note.id, 'title': note.title, 'body': note.body},
        status=201,
    )


def note_detail(request, pk):
    try:
        note = Note.objects.get(pk=pk)
    except Note.DoesNotExist:
        return JsonResponse({'error': 'یادداشت پیدا نشد.'}, status=404)

    return JsonResponse({'id': note.id, 'title': note.title, 'body': note.body})


def delete_note(request, pk):
    try:
        note = Note.objects.get(pk=pk)
    except Note.DoesNotExist:
        return JsonResponse({'error': 'یادداشت پیدا نشد.'}, status=404)

    note.delete()
    return JsonResponse({'deleted': True})
