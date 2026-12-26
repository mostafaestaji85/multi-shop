from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Otp, User


class OtpTests(TestCase):
    phone = '09123456789'

    def request_code(self):
        self.client.post(reverse('account:register'), {'phone': self.phone})
        return Otp.objects.get(phone=self.phone)

    def submit(self, otp, code):
        return self.client.post(reverse('account:check_otp') + '?token=' + otp.token, {'code': code})

    def test_correct_code_logs_in(self):
        otp = self.request_code()
        self.submit(otp, str(otp.code))
        self.assertIn('_auth_user_id', self.client.session)

    def test_expired_code_is_rejected(self):
        otp = self.request_code()
        Otp.objects.update(expiration_date=timezone.now() - timedelta(minutes=3))
        self.submit(otp, str(otp.code))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_attempts_are_limited(self):
        otp = self.request_code()
        for _ in range(Otp.MAX_ATTEMPTS):
            self.submit(otp, '1')
        self.submit(otp, str(otp.code))
        self.assertNotIn('_auth_user_id', self.client.session)


class LoginTests(TestCase):
    def test_email_login_and_safe_redirect(self):
        User.objects.create_user('09120000000', 'pass-123456')
        User.objects.update(email='a@example.com')
        response = self.client.post(
            reverse('account:user_login') + '?next=https://evil.example',
            {'username': 'a@example.com', 'password': 'pass-123456'},
        )
        self.assertRedirects(response, '/')
