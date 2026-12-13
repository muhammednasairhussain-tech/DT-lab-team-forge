from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date, timedelta
from hackathons.models import Hackathon
from teams.models import Team, TeamMember
from accounts.models import Profile


class TeamTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='leader1', password='password123')
        self.profile1 = Profile.objects.create(user=self.user1, full_name='Leader One', college='MIT', course='CS', skills='Python')
        self.user2 = User.objects.create_user(username='member1', password='password123')
        self.profile2 = Profile.objects.create(user=self.user2, full_name='Member One', college='Harvard', course='CS', skills='React')

        self.hackathon = Hackathon.objects.create(
            title='HackMIT 2026',
            description='Undergrad hackathon',
            organizer='MIT TechX',
            start_date=date.today() + timedelta(days=5),
            end_date=date.today() + timedelta(days=7),
            registration_deadline=date.today() + timedelta(days=3),
            location='Cambridge, MA'
        )

    def test_team_creation(self):
        self.client.login(username='leader1', password='password123')
        response = self.client.post(reverse('team_create'), {
            'name': 'Team Alpha',
            'hackathon': self.hackathon.id,
            'description': 'Building an innovative AI tool'
        })
        self.assertEqual(response.status_code, 302)
        team = Team.objects.get(name='Team Alpha')
        self.assertEqual(team.leader, self.user1)
        self.assertEqual(team.hackathon, self.hackathon)
        # Verify leader is also automatically a team member
        self.assertTrue(TeamMember.objects.filter(team=team, user=self.user1).exists())

    def test_prevent_duplicate_team_member(self):
        team = Team.objects.create(name='Team Beta', leader=self.user1, hackathon=self.hackathon, description='Test')
        TeamMember.objects.create(team=team, user=self.user1)

        # Attempt to add user1 again should violate unique_together
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            TeamMember.objects.create(team=team, user=self.user1)

    def test_my_teams_view(self):
        team = Team.objects.create(name='Team Gamma', leader=self.user1, hackathon=self.hackathon, description='Test')
        TeamMember.objects.create(team=team, user=self.user1)
        TeamMember.objects.create(team=team, user=self.user2)

        self.client.login(username='member1', password='password123')
        response = self.client.get(reverse('my_teams'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Team Gamma')
