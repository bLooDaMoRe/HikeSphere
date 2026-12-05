from django import forms
from .models import Trail


class TrailForm(forms.ModelForm):
    class Meta:
        model = Trail
        fields = [
            "name",
            "description",
            "location",
            "distance",
            "duration",
            "difficulty",
            "categories",
            "features",
        ]
        labels = {
            "name": "Trail name",
            "description": "Description",
            "location": "Location",
            "distance": "Distance (km)",
            "duration": "Estimated duration (minutes)",
            "difficulty": "Difficulty",
            "categories": "Categories",
            "features": "Features",
        }
        help_texts = {
            "distance": "Enter distance in kilometers.",
            "duration": "Enter estimated duration in minutes.",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Enter trail name"}),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Describe the route, terrain, elevation, or highlights...",
                    "rows": 4,
                }
            ),
            "distance": forms.NumberInput(
                attrs={
                    "placeholder": "e.g. 12.5",
                    "step": "any",
                    "min": "0.01",
                }
            ),
            "duration": forms.NumberInput(
                attrs={
                    "placeholder": "e.g. 450",
                    "step": "1",
                    "min": "1",
                }
            ),
            "categories": forms.SelectMultiple(attrs={"size": "5"}),
            "features": forms.SelectMultiple(attrs={"size": "5"}),
        }

    def clean_distance(self):
        distance = self.cleaned_data.get("distance")
        if distance is not None and distance <= 0:
            raise forms.ValidationError("Distance must be a positive number.")
        return distance

    def clean_duration(self):
        duration = self.cleaned_data.get("duration")
        if duration is not None and duration <= 0:
            raise forms.ValidationError("Duration must be a positive integer in minutes.")
        return duration