from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date, timedelta
from hackathons.models import Hackathon
from teams.models import Team, TeamMember
from vacancies.models import Vacancy
from accounts.models import Profile


class VacancyTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.leader = User.objects.create_user(username='leader', password='password123')
        Profile.objects.create(user=self.leader, full_name='Leader', college='Stanford', course='CS', skills='Python')

        self.other_user = User.objects.create_user(username='other', password='password123')
        Profile.objects.create(user=self.other_user, full_name='Other', college='MIT', course='CS', skills='React')

        self.hackathon = Hackathon.objects.create(
            title='CalHacks',
            description='Test event',
            organizer='Cal Hacks',
            start_date=date.today() + timedelta(days=5),
            end_date=date.today() + timedelta(days=7),
            registration_deadline=date.today() + timedelta(days=2),
            location='Berkeley, CA'
        )
        self.team = Team.objects.create(
            name='Innovators',
            leader=self.leader,
            hackathon=self.hackathon,
            description='Test team'
        )
        TeamMember.objects.create(team=self.team, user=self.leader)

    def test_leader_can_create_vacancy(self):
        self.client.login(username='leader', password='password123')
        response = self.client.post(reverse('vacancy_create', kwargs={'team_id': self.team.id}), {
            'title': 'Frontend Developer',
            'description': 'Help build web UI',
            'required_skills': 'React, CSS, JavaScript',
            'openings': 2,
            'status': 'open'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Vacancy.objects.filter(title='Frontend Developer', team=self.team).exists())
        vac = Vacancy.objects.get(title='Frontend Developer', team=self.team)
        self.assertEqual(vac.openings, 2)
        self.assertEqual(vac.skills_list, ['React', 'CSS', 'JavaScript'])

    def test_non_leader_cannot_create_vacancy(self):
        self.client.login(username='other', password='password123')
        response = self.client.post(reverse('vacancy_create', kwargs={'team_id': self.team.id}), {
            'title': 'Hacker Role',
            'description': 'Unauthorized post',
            'required_skills': 'None',
            'openings': 1,
            'status': 'open'
        })
        # Should redirect with permission denied message
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Vacancy.objects.filter(title='Hacker Role').exists())

    def test_non_leader_cannot_edit_vacancy(self):
        vac = Vacancy.objects.create(
            team=self.team,
            title='Backend Role',
            description='Original desc',
            required_skills='Python',
            openings=1,
            status='open'
        )
        self.client.login(username='other', password='password123')
        response = self.client.post(reverse('vacancy_edit', kwargs={'pk': vac.pk}), {
            'title': 'Compromised Role',
            'description': 'Malicious update',
            'required_skills': 'None',
            'openings': 5,
            'status': 'open'
        })
        self.assertEqual(response.status_code, 302)
        vac.refresh_from_db()
        self.assertEqual(vac.title, 'Backend Role')

    def test_vacancy_search(self):
        Vacancy.objects.create(
            team=self.team,
            title='Computer Vision Specialist',
            description='OpenCV and PyTorch experience',
            required_skills='Python, OpenCV, PyTorch',
            openings=1,
            status='open'
        )
        response = self.client.get(reverse('vacancy_list') + '?q=Vision')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Computer Vision Specialist')
