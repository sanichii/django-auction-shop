from django.contrib.auth.tokens import default_token_generator
from django.test import TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from .models import User


class AccountsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='buyer_test',
            email='buyer@test.com',
            password='StrongPassword123',
            role=User.Role.BUYER,
        )

    def test_user_role_properties(self):
        self.assertTrue(self.user.is_buyer)
        self.assertFalse(self.user.is_seller)

    def test_email_verification_link(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        url = reverse('accounts:verify_email', kwargs={'uidb64': uid, 'token': token})

        self.client.force_login(self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

        self.user.refresh_from_db()
        self.assertTrue(self.user.is_email_verified)

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse('accounts:dashboard'))
        self.assertEqual(response.status_code, 302)