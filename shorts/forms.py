from django import forms
from django.core.exceptions import ValidationError
from .models import ShortVideo

class ShortVideoForm(forms.ModelForm):
    class Meta:
        model = ShortVideo
        fields = ['video_type', 'youtube_url', 'video_file', 'title', 'description']
        widgets = {
            'youtube_url': forms.URLInput(attrs={'placeholder': 'Paste YouTube link (or leave blank to upload file)...'}),
            'title': forms.TextInput(attrs={'placeholder': 'Video title...'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell viewers about your video...'}),
        }

    def clean(self):
        cleaned = super().clean()
        if not cleaned.get('video_file') and not cleaned.get('youtube_url'):
            raise ValidationError("Please either paste a YouTube link or upload an .mp4/.webm video file!")
        return cleaned

    def clean_video_file(self):
        video = self.cleaned_data.get('video_file')
        if video and video.size > 200 * 1024 * 1024:
            raise ValidationError("Keep uploaded files under 200MB!")
        return video
