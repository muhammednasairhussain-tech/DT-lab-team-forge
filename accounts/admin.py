from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'college', 'course', 'created_at')
    search_fields = ('user__username', 'full_name', 'college', 'course', 'skills')
    list_filter = ('college', 'created_at')
