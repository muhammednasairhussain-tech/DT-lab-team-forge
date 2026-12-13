from django.db import models


class Hackathon(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    organizer = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField()
    registration_deadline = models.DateField()
    location = models.CharField(max_length=200, help_text="e.g. Campus Auditorium, Online, New York")
    website = models.URLField(blank=True, help_text="Official website or registration URL")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.title
