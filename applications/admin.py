from django.contrib import admin
from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'vacancy', 'status', 'applied_at')
    search_fields = ('student__username', 'vacancy__title', 'vacancy__team__name')
    list_filter = ('status', 'applied_at')
