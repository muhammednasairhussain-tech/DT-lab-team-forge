from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from datetime import date, timedelta
from hackathons.models import Hackathon
from teams.models import Team, TeamMember
from vacancies.models import Vacancy
from applications.models import Application
from notifications.models import Notification


class EndToEndUserFlowsTest(TestCase):
    """
    Simulates the exact 4 end-to-end user flows specified in the project specification.
    """
    def setUp(self):
        self.client1 = Client()
        self.client2 = Client()

        # Seed a hackathon
        self.hackathon = Hackathon.objects.create(
            title='PennApps 2026',
            description='Premier collegiate hackathon in Philadelphia.',
            organizer='Penn Engineering',
            start_date=date.today() + timedelta(days=20),
            end_date=date.today() + timedelta(days=22),
            registration_deadline=date.today() + timedelta(days=10),
            location='Philadelphia, PA',
            website='https://pennapps.com'
        )

    def test_complete_user_flow(self):
        # -----------------------------------------------------------------
        # FLOW 1: Register Student 1, Create Team, Post Vacancy, Logout
        # -----------------------------------------------------------------
        # 1. Register student 1
        reg_resp = self.client1.post(reverse('register'), {
            'username': 'student_leader',
            'email': 'leader@college.edu',
            'password': 'Password123!',
            'confirm_password': 'Password123!',
            'full_name': 'Leader Student',
            'college': 'Penn State',
            'course': 'Software Eng',
            'skills': 'Python, Django, SQL',
            'bio': 'Looking to win PennApps.'
        })
        self.assertEqual(reg_resp.status_code, 302)

        # 2. Complete/edit profile
        edit_resp = self.client1.post(reverse('profile_edit'), {
            'full_name': 'Leader Student Updated',
            'college': 'Penn State University',
            'course': 'Software Engineering',
            'skills': 'Python, Django, PostgreSQL, Docker',
            'bio': 'Passionate builder & leader.'
        })
        self.assertEqual(edit_resp.status_code, 302)

        # 3. View hackathons
        hack_resp = self.client1.get(reverse('hackathon_list'))
        self.assertEqual(hack_resp.status_code, 200)
        self.assertContains(hack_resp, 'PennApps 2026')

        # 4. Create team
        team_resp = self.client1.post(reverse('team_create'), {
            'name': 'Alpha Builders',
            'hackathon': self.hackathon.id,
            'description': 'AI Healthcare diagnostic assistant.'
        })
        self.assertEqual(team_resp.status_code, 302)
        team = Team.objects.get(name='Alpha Builders')
        user_leader = User.objects.get(username='student_leader')
        self.assertEqual(team.leader, user_leader)
        self.assertTrue(TeamMember.objects.filter(team=team, user=user_leader).exists())

        # 5. Create vacancy
        vac_resp = self.client1.post(reverse('vacancy_create', kwargs={'team_id': team.id}), {
            'title': 'Computer Vision Engineer',
            'description': 'Develop image segmentation model for x-rays.',
            'required_skills': 'PyTorch, OpenCV, Python',
            'openings': 1,
            'status': 'open'
        })
        self.assertEqual(vac_resp.status_code, 302)
        vacancy = Vacancy.objects.get(title='Computer Vision Engineer', team=team)
        self.assertEqual(vacancy.openings, 1)
        self.assertEqual(vacancy.status, 'open')

        # 6. Logout student 1
        logout_resp1 = self.client1.get(reverse('logout'))
        self.assertEqual(logout_resp1.status_code, 302)

        # -----------------------------------------------------------------
        # FLOW 2: Register Student 2, Browse Vacancies, Apply, Logout
        # -----------------------------------------------------------------
        # 1. Register student 2
        reg_resp2 = self.client2.post(reverse('register'), {
            'username': 'student_applicant',
            'email': 'applicant@college.edu',
            'password': 'Password123!',
            'confirm_password': 'Password123!',
            'full_name': 'Applicant Student',
            'college': 'Cornell University',
            'course': 'Data Science',
            'skills': 'PyTorch, Python, OpenCV',
            'bio': 'CV researcher with multiple published models.'
        })
        self.assertEqual(reg_resp2.status_code, 302)

        # 2. Browse vacancies
        vac_list_resp = self.client2.get(reverse('vacancy_list'))
        self.assertEqual(vac_list_resp.status_code, 200)
        self.assertContains(vac_list_resp, 'Computer Vision Engineer')

        # 3. Open vacancy
        vac_detail_resp = self.client2.get(reverse('vacancy_detail', kwargs={'pk': vacancy.pk}))
        self.assertEqual(vac_detail_resp.status_code, 200)
        self.assertContains(vac_detail_resp, 'Apply for this Role')

        # 4. Apply
        apply_resp = self.client2.post(reverse('apply_to_vacancy', kwargs={'vacancy_id': vacancy.pk}), {
            'message': 'Hi! I have 2 years of OpenCV & PyTorch experience and won first place in a medical imaging challenge.'
        })
        self.assertEqual(apply_resp.status_code, 302)
        user_applicant = User.objects.get(username='student_applicant')
        self.assertTrue(Application.objects.filter(student=user_applicant, vacancy=vacancy).exists())
        app = Application.objects.get(student=user_applicant, vacancy=vacancy)
        self.assertEqual(app.status, 'pending')

        # 5. Logout student 2
        self.client2.get(reverse('logout'))

        # -----------------------------------------------------------------
        # FLOW 3: Login as Team Leader, Review, Accept Application
        # -----------------------------------------------------------------
        # 1. Login as team leader
        self.client1.post(reverse('login'), {
            'username': 'student_leader',
            'password': 'Password123!'
        })

        # 2. Leader receives notification
        notif_leader = Notification.objects.filter(recipient=user_leader).first()
        self.assertIsNotNone(notif_leader)
        self.assertIn('has applied for your', notif_leader.message)

        # 3. View manage applications
        manage_resp = self.client1.get(reverse('manage_applications'))
        self.assertEqual(manage_resp.status_code, 200)
        self.assertContains(manage_resp, 'Applicant Student')
        self.assertContains(manage_resp, 'Computer Vision Engineer')

        # 4. Accept application
        accept_resp = self.client1.post(reverse('accept_application', kwargs={'application_id': app.id}))
        self.assertEqual(accept_resp.status_code, 302)

        # Verify application status updated to accepted
        app.refresh_from_db()
        self.assertEqual(app.status, 'accepted')

        # Verify student becomes team member
        self.assertTrue(TeamMember.objects.filter(team=team, user=user_applicant).exists())

        # Verify vacancy was closed because openings reached 0
        vacancy.refresh_from_db()
        self.assertEqual(vacancy.openings, 0)
        self.assertEqual(vacancy.status, 'closed')

        # Verify notification created for applicant
        notif_applicant = Notification.objects.filter(recipient=user_applicant).first()
        self.assertIsNotNone(notif_applicant)
        self.assertIn('accepted', notif_applicant.message.lower())

        self.client1.get(reverse('logout'))

        # -----------------------------------------------------------------
        # FLOW 4: Login as Applicant, Check Notifications, Applications, Teams
        # -----------------------------------------------------------------
        # 1. Login as applicant
        self.client2.post(reverse('login'), {
            'username': 'student_applicant',
            'password': 'Password123!'
        })

        # 2. Check notification page
        notif_resp = self.client2.get(reverse('notification_list'))
        self.assertEqual(notif_resp.status_code, 200)
        self.assertContains(notif_resp, 'accepted')

        # 3. Check My Applications
        my_apps_resp = self.client2.get(reverse('my_applications'))
        self.assertEqual(my_apps_resp.status_code, 200)
        self.assertContains(my_apps_resp, 'Accepted')

        # 4. Check My Teams
        my_teams_resp = self.client2.get(reverse('my_teams'))
        self.assertEqual(my_teams_resp.status_code, 200)
        self.assertContains(my_teams_resp, 'Alpha Builders')
