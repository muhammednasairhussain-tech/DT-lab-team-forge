from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    full_name = models.CharField(max_length=150)
    college = models.CharField(max_length=200)
    course = models.CharField(max_length=150)
    skills = models.TextField(help_text="Comma-separated skills (e.g. Python, Django, React, SQL)")
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def skills_list(self):
        """Return skills as a clean list of strings."""
        if not self.skills:
            return []
        return [s.strip() for s in self.skills.split(',') if s.strip()]

    def __str__(self):
        return f"{self.full_name or self.user.username} ({self.user.username})"
