from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        BUYER = 'buyer', 'خریدار'
        SELLER = 'seller', 'فروشنده'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.BUYER,
        verbose_name='نقش کاربر',
    )
    email = models.EmailField(unique=True, verbose_name='ایمیل')
    phone = models.CharField(
        max_length=15,
        blank=True,
        null=True,
        verbose_name='شماره تماس',
    )
    is_email_verified = models.BooleanField(
        default=False,
        verbose_name='تایید ایمیل',
    )
    is_phone_verified = models.BooleanField(
        default=False,
        verbose_name='تایید شماره تماس',
    )

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_seller(self):
        return self.role == self.Role.SELLER

    @property
    def is_buyer(self):
        return self.role == self.Role.BUYER