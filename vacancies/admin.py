from django.contrib import admin
from .models import Vacancy


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ('title', 'team', 'openings', 'status', 'created_at')
    search_fields = ('title', 'team__name', 'required_skills', 'description')
    list_filter = ('status', 'created_at')
