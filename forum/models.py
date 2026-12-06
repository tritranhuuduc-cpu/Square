import uuid
from django.db import models
from django.conf import settings

class Space(models.Model):
    name = models.CharField(max_length=50, unique=True)
    icon = models.CharField(max_length=10, default="🪐")
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.icon} {self.name}"

class Thread(models.Model):
    POST_CHOICES = [
        ('question', 'Question'),
        ('post', 'Post'),
    ]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='threads')
    space = models.ForeignKey(Space, on_delete=models.SET_NULL, null=True, blank=True, related_name='threads')
    post_type = models.CharField(max_length=10, choices=POST_CHOICES, default='question')
    title = models.CharField(max_length=250)
    body = models.TextField(blank=True)
    image = models.ImageField(upload_to='forum_images/', blank=True, null=True)
    upvotes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='upvoted_threads', blank=True)
    downvotes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='downvoted_threads', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def score(self):
        return self.upvotes.count() - self.downvotes.count()

    def top_answer(self):
        return self.comments.filter(parent__isnull=True).first()

class Comment(models.Model):
    thread = models.ForeignKey(Thread, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='replies')
    body = models.TextField()  # The Answer or Sub-Reply
    upvotes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='upvoted_comments', blank=True)
    downvotes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='downvoted_comments', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def score(self):
        return self.upvotes.count() - self.downvotes.count()
