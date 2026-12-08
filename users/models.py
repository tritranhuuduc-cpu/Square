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

class Report(models.Model):
    CONTENT_TYPES = [
        ('video', 'Video (Long/Short)'),
        ('thread', 'Forum Question'),
        ('comment', 'Forum Answer'),
        ('chat', 'Chat Message'),
        ('user', 'User Profile'),
    ]
    reporter = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='filed_reports')
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    object_id = models.CharField(max_length=100)
    reason = models.CharField(max_length=250)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.content_type}] {self.reason} (by @{self.reporter.username})"
