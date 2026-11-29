from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField


class User(AbstractUser):
    class UserRoles(models.TextChoices):
        BARBER = "B", "Barber"
        CLIENT = "C", "Client"

    phone_number = PhoneNumberField(unique=True)
    role = models.CharField(
        max_length=1, choices=UserRoles.choices, default=UserRoles.CLIENT
    )

    def __str__(self):
        return f"{self.username}"


class BarberProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="barber",
    )
    bio = models.TextField(null=True, blank=True)
    photo = models.ImageField(upload_to="barbers/", blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user}"


class ClientProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="client",
    )

    def __str__(self):
        return f"{self.user}"
