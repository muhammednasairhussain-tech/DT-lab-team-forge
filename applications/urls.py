from django.urls import path
from . import views

urlpatterns = [
    path('apply/<int:vacancy_id>/', views.apply_to_vacancy, name='apply_to_vacancy'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('manage/', views.manage_applications, name='manage_applications'),
    path('manage/team/<int:team_id>/', views.manage_applications, name='manage_team_applications'),
    path('<int:application_id>/accept/', views.accept_application, name='accept_application'),
    path('<int:application_id>/reject/', views.reject_application, name='reject_application'),
]
