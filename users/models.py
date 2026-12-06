from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    credential = models.CharField(max_length=120, blank=True, help_text="Short profile headline")
    bio = models.TextField(max_length=500, blank=True)
    employment = models.CharField(max_length=120, blank=True)
    education = models.CharField(max_length=120, blank=True)
    location = models.CharField(max_length=120, blank=True)
    knows_about = models.CharField(max_length=250, blank=True, help_text="Comma-separated topics (e.g. Math, Science, Coding)")
    following = models.ManyToManyField('self', symmetrical=False, related_name='followers', blank=True)
