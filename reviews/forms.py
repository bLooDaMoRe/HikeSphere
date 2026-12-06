from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    MAX_COMMENT_LENGTH = 1000

    trail_name = forms.CharField(
        label="Trail",
        required=False,
        disabled=True,
    )

    class Meta:
        model = Review
        fields = ["rating", "comment"]
        labels = {
            "rating": "Rating",
            "comment": "Comment",
        }
        help_texts = {
            "rating": "Select a score from 1 (lowest) to 5 (highest).",
            "comment": "Optional notes about the trail (up to 1000 characters).",
        }
        widgets = {
            "rating": forms.NumberInput(attrs={"min": 1, "max": 5}),
            "comment": forms.Textarea(
                attrs={
                    "rows": 4,
                    "maxlength": 1000,
                    "placeholder": "Share your experience on this trail...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.trail_id:
            self.fields["trail_name"].initial = self.instance.trail.name

    def clean_rating(self):
        rating = self.cleaned_data.get("rating")
        if rating is None or rating < 1 or rating > 5:
            raise forms.ValidationError(
                "Rating must be between 1 and 5."
            )
        return rating

    def clean_comment(self):
        comment = self.cleaned_data.get("comment", "")
        if len(comment) > self.MAX_COMMENT_LENGTH:
            raise forms.ValidationError(
                f"Comment cannot exceed {self.MAX_COMMENT_LENGTH} characters."
            )
        return comment