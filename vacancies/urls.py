from django.urls import path
from . import views

urlpatterns = [
    path('', views.vacancy_list, name='vacancy_list'),
    path('<int:pk>/', views.vacancy_detail, name='vacancy_detail'),
    path('team/<int:team_id>/create/', views.vacancy_create, name='vacancy_create'),
    path('<int:pk>/edit/', views.vacancy_edit, name='vacancy_edit'),
    path('<int:pk>/toggle/', views.vacancy_toggle_status, name='vacancy_toggle_status'),
    path('<int:pk>/delete/', views.vacancy_delete, name='vacancy_delete'),
]
