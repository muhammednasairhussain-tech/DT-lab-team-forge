from django.urls import path
from . import views

urlpatterns = [
    path('', views.team_list, name='team_list'),
    path('create/', views.team_create, name='team_create'),
    path('my-teams/', views.my_teams, name='my_teams'),
    path('<int:pk>/', views.team_detail, name='team_detail'),
]
