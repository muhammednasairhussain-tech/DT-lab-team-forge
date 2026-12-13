from django.contrib import admin
from .models import Hackathon


@admin.register(Hackathon)
class HackathonAdmin(admin.ModelAdmin):
    list_display = ('title', 'organizer', 'location', 'start_date', 'end_date', 'registration_deadline')
    search_fields = ('title', 'organizer', 'location', 'description')
    list_filter = ('start_date', 'location')
