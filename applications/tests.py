from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date, timedelta
from hackathons.models import Hackathon
from teams.models import Team, TeamMember
from vacancies.models import Vacancy
from applications.models import Application
from notifications.models import Notification
from accounts.models import Profile


class ApplicationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.leader = User.objects.create_user(username='teamleader', password='password123')
        Profile.objects.create(user=self.leader, full_name='Team Leader', college='MIT', course='EECS', skills='Python')

        self.applicant = User.objects.create_user(username='applicant', password='password123')
        Profile.objects.create(user=self.applicant, full_name='Applicant One', college='Stanford', course='CS', skills='Django, React')

        self.other_user = User.objects.create_user(username='randomuser', password='password123')
        Profile.objects.create(user=self.other_user, full_name='Random User', college='Berkeley', course='CS', skills='C++')

        self.hackathon = Hackathon.objects.create(
            title='AI Hackathon',
            description='Test event',
            organizer='AI Lab',
            start_date=date.today() + timedelta(days=5),
            end_date=date.today() + timedelta(days=7),
            registration_deadline=date.today() + timedelta(days=2),
            location='Online'
        )
        self.team = Team.objects.create(
            name='Alpha Team',
            leader=self.leader,
            hackathon=self.hackathon,
            description='AI team'
        )
        TeamMember.objects.create(team=self.team, user=self.leader)

        self.vacancy = Vacancy.objects.create(
            team=self.team,
            title='Backend Engineer',
            description='Looking for Django dev',
            required_skills='Python, Django',
            openings=1,
            status='open'
        )

    def test_apply_to_vacancy(self):
        self.client.login(username='applicant', password='password123')
        response = self.client.post(reverse('apply_to_vacancy', kwargs={'vacancy_id': self.vacancy.id}), {
            'message': 'Hello, I would love to join!'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Application.objects.filter(student=self.applicant, vacancy=self.vacancy).exists())
        app = Application.objects.get(student=self.applicant, vacancy=self.vacancy)
        self.assertEqual(app.status, 'pending')

        # Check notification sent to leader
        self.assertTrue(Notification.objects.filter(recipient=self.leader).exists())

    def test_prevent_duplicate_application(self):
        Application.objects.create(student=self.applicant, vacancy=self.vacancy, message='First application')

        self.client.login(username='applicant', password='password123')
        response = self.client.post(reverse('apply_to_vacancy', kwargs={'vacancy_id': self.vacancy.id}), {
            'message': 'Second application'
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Application.objects.filter(student=self.applicant, vacancy=self.vacancy).count(), 1)

    def test_cannot_apply_to_closed_vacancy(self):
        self.vacancy.status = 'closed'
        self.vacancy.save()

        self.client.login(username='applicant', password='password123')
        response = self.client.post(reverse('apply_to_vacancy', kwargs={'vacancy_id': self.vacancy.id}), {
            'message': 'Trying to apply to closed vacancy'
        })
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Application.objects.filter(student=self.applicant, vacancy=self.vacancy).exists())

    def test_accept_application_adds_member_and_closes_vacancy(self):
        app = Application.objects.create(student=self.applicant, vacancy=self.vacancy, message='Please accept me')

        self.client.login(username='teamleader', password='password123')
        response = self.client.post(reverse('accept_application', kwargs={'application_id': app.id}))
        self.assertEqual(response.status_code, 302)

        app.refresh_from_db()
        self.assertEqual(app.status, 'accepted')

        # Check student added to TeamMember
        self.assertTrue(TeamMember.objects.filter(team=self.team, user=self.applicant).exists())

        # Check openings decremented and closed since openings was 1
        self.vacancy.refresh_from_db()
        self.assertEqual(self.vacancy.openings, 0)
        self.assertEqual(self.vacancy.status, 'closed')

        # Check notification created for applicant
        self.assertTrue(Notification.objects.filter(recipient=self.applicant, message__icontains='accepted').exists())

    def test_reject_application_does_not_add_member(self):
        app = Application.objects.create(student=self.applicant, vacancy=self.vacancy, message='Please review')

        self.client.login(username='teamleader', password='password123')
        response = self.client.post(reverse('reject_application', kwargs={'application_id': app.id}))
        self.assertEqual(response.status_code, 302)

        app.refresh_from_db()
        self.assertEqual(app.status, 'rejected')

        # Check student was NOT added to team
        self.assertFalse(TeamMember.objects.filter(team=self.team, user=self.applicant).exists())

        # Check notification created for applicant
        self.assertTrue(Notification.objects.filter(recipient=self.applicant, message__icontains='rejected').exists())

    def test_unauthorized_user_cannot_accept_application(self):
        app = Application.objects.create(student=self.applicant, vacancy=self.vacancy, message='Pitch')

        # Log in as random user who is not leader
        self.client.login(username='randomuser', password='password123')
        response = self.client.post(reverse('accept_application', kwargs={'application_id': app.id}))
        self.assertEqual(response.status_code, 302)

        app.refresh_from_db()
        self.assertEqual(app.status, 'pending')
        self.assertFalse(TeamMember.objects.filter(team=self.team, user=self.applicant).exists())
