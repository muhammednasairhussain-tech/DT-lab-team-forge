from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from notifications.models import Notification


class NotificationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='notifuser', password='password123')
        self.notification = Notification.objects.create(
            recipient=self.user,
            message='Test notification alert',
            link='/applications/my-applications/'
        )

    def test_notification_list_and_mark_all_read(self):
        self.client.login(username='notifuser', password='password123')
        response = self.client.get(reverse('notification_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Test notification alert')

        # Test mark all as read
        post_response = self.client.post(reverse('notification_list'), {'mark_all_read': '1'})
        self.assertEqual(post_response.status_code, 302)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)

    def test_mark_single_notification_read(self):
        self.client.login(username='notifuser', password='password123')
        response = self.client.get(reverse('mark_notification_read', kwargs={'pk': self.notification.pk}))
        self.assertEqual(response.status_code, 302)
        self.notification.refresh_from_db()
        self.assertTrue(self.notification.is_read)
