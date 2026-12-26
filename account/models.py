from datetime import timedelta

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db.models import F
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, phone, password=None):
        """
        Creates and saves a User with the given email, date of
        birth and password.
        """
        if not phone:
            raise ValueError("Users must have a phone number")

        user = self.model(
            phone=phone,
        )

        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None):
        """
        Creates and saves a superuser with the given email, date of
        birth and password.
        """
        user = self.create_user(
            phone,
            password=password,
        )
        user.is_admin = True
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    email = models.EmailField(
        verbose_name="آدرس ایمیل",
        max_length=255,
        unique=True,
        blank=True,
        null=True,
    )
    fullname = models.CharField(max_length=50,verbose_name="نام و نام خ انوادگی")
    is_active = models.BooleanField(default=True)
    is_admin = models.BooleanField(default=False)
    phone = models.CharField(max_length=12,unique=True, verbose_name="شماره تلفن")
    objects = UserManager()
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"


    def __str__(self):
        return self.phone

    def has_perm(self, perm, obj=None):
        "Does the user have a specific permission?"
        # Simplest possible answer: Yes, always
        return True

    def has_module_perms(self, app_label):
        "Does the user have permissions to view the app `app_label`?"
        # Simplest possible answer: Yes, always
        return True

    @property
    def is_staff(self):
        "Is the user a member of staff?"
        # Simplest possible answer: All admins are staff
        return self.is_admin


class Otp(models.Model):
    LIFETIME = timedelta(minutes=2)
    MAX_ATTEMPTS = 5

    token = models.CharField(max_length=200,null=True,blank=True)
    phone = models.CharField(max_length=11, verbose_name="شماره تلفن")
    code = models.PositiveIntegerField(verbose_name="کد")
    attempts = models.PositiveSmallIntegerField(default=0)
    expiration_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.phone

    def is_unusable(self):
        # "expiration_date" holds the creation time.
        expired = timezone.now() > self.expiration_date + self.LIFETIME
        return expired or self.attempts >= self.MAX_ATTEMPTS

    def check_code(self, code):
        """Count the attempt and compare the code."""
        Otp.objects.filter(pk=self.pk).update(attempts=F('attempts') + 1)
        return str(self.code) == code.strip()


class Address(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE,related_name='address')
    address = models.TextField()
    fullname = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.CharField(max_length=11)
    postal_code = models.CharField(max_length=11)