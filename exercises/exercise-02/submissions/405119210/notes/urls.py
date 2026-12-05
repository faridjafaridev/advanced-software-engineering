from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('api/notes/', views.notes_view, name='notes_view'),
    path('api/notes/<int:pk>/', views.note_detail, name='note_detail'),
]
