from django.contrib import admin
from .models import Team, TeamMember


class TeamMemberInline(admin.TabularInline):
    model = TeamMember
    extra = 1


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('name', 'leader', 'hackathon', 'created_at')
    search_fields = ('name', 'leader__username', 'hackathon__title')
    list_filter = ('hackathon', 'created_at')
    inlines = [TeamMemberInline]


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('team', 'user', 'joined_at')
    search_fields = ('team__name', 'user__username')
    list_filter = ('joined_at',)
