from django import forms
from django.core.exceptions import ValidationError
from .models import ShortVideo

class ShortVideoForm(forms.ModelForm):
    class Meta:
        model = ShortVideo
        fields = ['video_type', 'video_file', 'title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Video title...'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Tell viewers about your video...'}),
        }

    def clean_video_file(self):
        video = self.cleaned_data.get('video_file')
        if not video:
            raise ValidationError("Please select an .mp4 or .webm video file to upload!")
        if video.size > 200 * 1024 * 1024:
            raise ValidationError("Keep uploaded files under 200MB!")
        return video
