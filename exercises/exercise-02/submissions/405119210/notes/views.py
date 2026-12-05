import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Note


def parse_json_body(request):
    if not request.body:
        return {}
    try:
        data = json.loads(request.body.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    return data


def index(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    return JsonResponse({
        'status': 'ok',
        'service': 'notes-api',
        'endpoints': [
            'GET /api/notes/',
            'POST /api/notes/',
            'GET /api/notes/<id>/',
            'PUT /api/notes/<id>/',
            'PATCH /api/notes/<id>/',
            'DELETE /api/notes/<id>/',
        ],
    })


@csrf_exempt
def note_list(request):
    if request.method == 'GET':
        queryset = Note.objects.all()
        done_param = request.GET.get('done')
        if done_param is not None:
            if done_param.lower() == 'true':
                queryset = queryset.filter(is_done=True)
            elif done_param.lower() == 'false':
                queryset = queryset.filter(is_done=False)

        q = request.GET.get('q', '').strip()
        if q:
            queryset = queryset.filter(title__icontains=q)

        items = [note.to_dict() for note in queryset]
        return JsonResponse({'notes': items, 'count': len(items)})

    if request.method == 'POST':
        data = parse_json_body(request)
        if data is None:
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)

        title = str(data.get('title', '')).strip()
        if not title:
            return JsonResponse({'error': 'title is required'}, status=400)

        body = str(data.get('body', ''))
        is_done = bool(data.get('is_done', False))

        note = Note.objects.create(title=title, body=body, is_done=is_done)
        return JsonResponse(note.to_dict(), status=201)

    return JsonResponse({'error': 'Method not allowed'}, status=405)


@csrf_exempt
def note_detail(request, pk):
    try:
        note = Note.objects.get(pk=pk)
    except Note.DoesNotExist:
        return JsonResponse({'error': 'Note not found'}, status=404)

    if request.method == 'GET':
        return JsonResponse(note.to_dict())

    if request.method in ('PUT', 'PATCH'):
        data = parse_json_body(request)
        if data is None:
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)

        if request.method == 'PUT' or 'title' in data:
            title = str(data.get('title', '')).strip()
            if not title:
                return JsonResponse({'error': 'title is required'}, status=400)
            note.title = title

        if request.method == 'PUT' or 'body' in data:
            note.body = str(data.get('body', ''))

        if request.method == 'PUT' or 'is_done' in data:
            note.is_done = bool(data.get('is_done', False))

        note.save()
        return JsonResponse(note.to_dict())

    if request.method == 'DELETE':
        note.delete()
        return JsonResponse({'deleted': True, 'id': pk})

    return JsonResponse({'error': 'Method not allowed'}, status=405)
