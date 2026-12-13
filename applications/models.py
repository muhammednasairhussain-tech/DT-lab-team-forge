from django.db import models
from django.contrib.auth.models import User
from vacancies.models import Vacancy


class Application(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    vacancy = models.ForeignKey(Vacancy, on_delete=models.CASCADE, related_name='applications')
    message = models.TextField(help_text="Introduce yourself and explain why you're a good fit for this role")
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'vacancy')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.student.username} -> {self.vacancy.title} ({self.status.capitalize()})"
