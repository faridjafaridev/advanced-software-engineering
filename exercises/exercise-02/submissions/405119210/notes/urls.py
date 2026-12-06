from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/notes/', views.notes_view, name='notes_view'),
    path('api/notes/add/', views.add_note, name='add_note'),
    path('api/notes/<int:pk>/', views.note_detail, name='note_detail'),
    path('api/notes/delete/<int:pk>/', views.delete_note, name='delete_note'),
]
