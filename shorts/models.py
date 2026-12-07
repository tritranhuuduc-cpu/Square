import re
import uuid
from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator

class ShortVideo(models.Model):
    VIDEO_TYPES = [
        ('long', 'Long (Widescreen Video)'),
        ('short', 'Short (Vertical Clip)'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='shorts')
    video_type = models.CharField(max_length=10, choices=VIDEO_TYPES, default='long')
    video_file = models.FileField(
        upload_to='shorts_videos/',
        validators=[FileExtensionValidator(allowed_extensions=['mp4', 'webm'])],
        blank=True,
        null=True,
    )
    youtube_url = models.URLField(blank=True, null=True, help_text="Paste any YouTube or YouTube Shorts link")
    title = models.CharField(max_length=120, default="Untitled Video")
    description = models.TextField(max_length=500, blank=True)
    likes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='liked_shorts', blank=True)
    saves = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='saved_shorts', blank=True)
    shares = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def top_comments(self):
        return self.comments.filter(parent__isnull=True)

    def get_youtube_id(self):
        if not self.youtube_url:
            return None
        match = re.search(r'(?:v=|\/embed\/|\/shorts\/|youtu\.be\/)([0-9A-Za-z_-]{11})', self.youtube_url)
        return match.group(1) if match else None

    def get_youtube_embed(self):
        vid_id = self.get_youtube_id()
        if not vid_id:
            return None
        slash = chr(47)
        return f"https:{slash}{slash}youtube.com{slash}embed{slash}{vid_id}"

    def get_youtube_thumb(self):
        vid_id = self.get_youtube_id()
        if not vid_id:
            return None
        slash = chr(47)
        return f"https:{slash}{slash}youtube.com{slash}vi{slash}{vid_id}{slash}hqdefault.jpg"


class ShortComment(models.Model):
    short = models.ForeignKey(ShortVideo, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')
    body = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
