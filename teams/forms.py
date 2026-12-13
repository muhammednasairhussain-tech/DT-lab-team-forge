from django import forms
from .models import Team
from hackathons.models import Hackathon


class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ['name', 'hackathon', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CodeForge Explorers'}),
            'hackathon': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'What are your team goals or project ideas?'}),
        }

    def __init__(self, *args, **kwargs):
        initial_hackathon = kwargs.pop('initial_hackathon', None)
        super().__init__(*args, **kwargs)
        if initial_hackathon:
            self.fields['hackathon'].initial = initial_hackathon
