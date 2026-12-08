from django import forms
from .models import Thread, Space

class ThreadForm(forms.ModelForm):
    class Meta:
        model = Thread
        fields = ['space', 'title', 'body', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Start your question with "What", "How", "Why", etc.'}),
            'body': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Add context, details, or code (optional)...'}),
        }

class SpaceForm(forms.ModelForm):
    class Meta:
        model = Space
        fields = ['name', 'icon', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Space name (e.g. Math, Coding, Astronomy)'}),
            'icon': forms.TextInput(attrs={'placeholder': 'Emoji icon (e.g. 📐, 💻, 🔭)'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'What is this Space about?'}),
        }
