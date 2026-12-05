from django import forms
from django.utils import timezone
from .models import Activity, Participation


class ActivityForm(forms.ModelForm):
    class Meta:
        model = Activity
        fields = [
            "title",
            "description",
            "trail",
            "start_date",
            "max_participants",
        ]
        labels = {
            "title": "Activity title",
            "description": "Description",
            "trail": "Trail",
            "start_date": "Start date and time",
            "max_participants": "Maximum participants",
        }
        help_texts = {
            "start_date": "Choose a future date and time for the activity.",
            "max_participants": "Minimum of 2 participants is required.",
        }
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Enter activity title"}),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Add meeting point details, pace, gear notes, or schedule...",
                    "rows": 4,
                }
            ),
            "start_date": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "max_participants": forms.NumberInput(
                attrs={
                    "placeholder": "e.g. 10",
                    "min": "2",
                    "step": "1",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["start_date"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]

    def clean_start_date(self):
        start_date = self.cleaned_data.get("start_date")
        if start_date is not None:
            now = timezone.now()
            if timezone.is_naive(start_date) and timezone.is_aware(now):
                start_date = timezone.make_aware(start_date, timezone.get_current_timezone())
            if start_date < now:
                raise forms.ValidationError("Start date and time cannot be in the past.")
        return start_date

    def clean_max_participants(self):
        max_participants = self.cleaned_data.get("max_participants")
        if max_participants is not None and max_participants < 2:
            raise forms.ValidationError("Maximum participants must be at least 2.")
        return max_participants


class ParticipationForm(forms.ModelForm):
    class Meta:
        model = Participation
        fields = []