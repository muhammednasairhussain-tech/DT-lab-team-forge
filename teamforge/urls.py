from django.contrib import admin
from django.urls import path, include
from .views import home_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('accounts/', include('accounts.urls')),
    path('hackathons/', include('hackathons.urls')),
    path('teams/', include('teams.urls')),
    path('vacancies/', include('vacancies.urls')),
    path('applications/', include('applications.urls')),
    path('notifications/', include('notifications.urls')),
]
