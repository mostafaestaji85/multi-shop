from django.contrib.auth.backends import ModelBackend

from account.models import User


class EmailAUTHBackend(ModelBackend):
    """Log in with an email address instead of a phone number."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if not username or not password:
            return None
        user = User.objects.filter(email=username).first()
        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
