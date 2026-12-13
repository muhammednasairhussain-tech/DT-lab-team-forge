from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from accounts.models import Profile


class AccountsAuthTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        self.logout_url = reverse('logout')
        self.profile_edit_url = reverse('profile_edit')

    def test_student_registration(self):
        response = self.client.post(self.register_url, {
            'username': 'newstudent',
            'email': 'student@college.edu',
            'password': 'SecurePassword123!',
            'confirm_password': 'SecurePassword123!',
            'full_name': 'New Student',
            'college': 'Stanford University',
            'course': 'Computer Science',
            'skills': 'Python, Django, PostgreSQL',
            'bio': 'Passionate about web apps.'
        })
        self.assertEqual(response.status_code, 302)  # Redirects to home upon login
        self.assertTrue(User.objects.filter(username='newstudent').exists())
        user = User.objects.get(username='newstudent')
        self.assertTrue(hasattr(user, 'profile'))
        self.assertEqual(user.profile.full_name, 'New Student')
        self.assertEqual(user.profile.college, 'Stanford University')
        self.assertEqual(user.profile.skills_list, ['Python', 'Django', 'PostgreSQL'])

    def test_registration_password_mismatch(self):
        response = self.client.post(self.register_url, {
            'username': 'mismatchuser',
            'email': 'mismatch@college.edu',
            'password': 'Password123!',
            'confirm_password': 'DifferentPassword456!',
            'full_name': 'Mismatch User',
            'college': 'Test College',
            'course': 'Test Course',
            'skills': 'Python',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='mismatchuser').exists())

    def test_student_login_and_logout(self):
        user = User.objects.create_user(username='testuser', password='password123')
        Profile.objects.create(user=user, full_name='Test User', college='MIT', course='CS', skills='Python')

        # Test login
        response = self.client.post(self.login_url, {
            'username': 'testuser',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 302)

        # Test logout
        response = self.client.get(self.logout_url)
        self.assertEqual(response.status_code, 302)

    def test_profile_update(self):
        user = User.objects.create_user(username='profileuser', password='password123')
        profile = Profile.objects.create(user=user, full_name='Old Name', college='Old College', course='Old Course', skills='Java')
        self.client.login(username='profileuser', password='password123')

        response = self.client.post(self.profile_edit_url, {
            'full_name': 'Updated Name',
            'college': 'New College',
            'course': 'New Course',
            'skills': 'Python, Django, React',
            'bio': 'Updated bio statement'
        })
        self.assertEqual(response.status_code, 302)
        profile.refresh_from_db()
        self.assertEqual(profile.full_name, 'Updated Name')
        self.assertEqual(profile.college, 'New College')
        self.assertEqual(profile.skills_list, ['Python', 'Django', 'React'])
