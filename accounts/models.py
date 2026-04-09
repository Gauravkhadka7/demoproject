from django.db import models
from django.contrib.auth.models import AbstractUser
from .managers import CustomUserManager

GENDER_CHOICES = [
    ('M', 'Male'),
    ('F', 'Female'),
    ('NG', 'Not Given'),
]

class CustomUser(AbstractUser):
    phone = models.CharField(max_length=20)
    gender = models.CharField(max_length=10,  choices=GENDER_CHOICES)
    REQUIRED_FIELDS = ["email", "phone", "gender"]

    objects = CustomUserManager()

    def __str__(self):
        return self.username