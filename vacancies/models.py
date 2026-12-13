from django.db import models
from teams.models import Team


class Vacancy(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed'),
    ]

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='vacancies')
    title = models.CharField(max_length=150, help_text="e.g. Backend Developer, UI/UX Designer, ML Engineer")
    description = models.TextField(help_text="Role responsibilities and what you are looking for")
    required_skills = models.TextField(help_text="Comma-separated skills (e.g. Python, Django, SQL)")
    openings = models.PositiveIntegerField(default=1, help_text="Number of students needed")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def skills_list(self):
        """Return required skills as a clean list of strings."""
        if not self.required_skills:
            return []
        return [s.strip() for s in self.required_skills.split(',') if s.strip()]

    @property
    def is_open(self):
        return self.status == 'open' and self.openings > 0

    def __str__(self):
        return f"{self.title} at {self.team.name} ({self.status.capitalize()})"
