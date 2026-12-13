from django.db import models
from django.contrib.auth.models import User
from hackathons.models import Hackathon


class Team(models.Model):
    name = models.CharField(max_length=150)
    leader = models.ForeignKey(User, on_delete=models.CASCADE, related_name='led_teams')
    hackathon = models.ForeignKey(Hackathon, on_delete=models.CASCADE, related_name='teams')
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.hackathon.title})"

    def is_user_member(self, user):
        """Check if a given user is already a member of this team."""
        if not user or not user.is_authenticated:
            return False
        return self.members.filter(user=user).exists()


class TeamMember(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='team_memberships')
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('team', 'user')
        ordering = ['joined_at']

    def __str__(self):
        return f"{self.user.username} - {self.team.name}"
