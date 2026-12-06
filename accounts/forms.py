from datetime import date
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, Profile


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "birth_date",
            "preferred_difficulty",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["username"].label = "Username"
        self.fields["username"].widget.attrs.update({"placeholder": "Enter username"})

        self.fields["email"].label = "Email address"
        self.fields["email"].widget.attrs.update({"placeholder": "name@example.com"})

        self.fields["first_name"].label = "First name"
        self.fields["first_name"].widget.attrs.update({"placeholder": "Enter first name"})

        self.fields["last_name"].label = "Last name"
        self.fields["last_name"].widget.attrs.update({"placeholder": "Enter last name"})

        self.fields["birth_date"].label = "Birth date"
        self.fields["birth_date"].widget = forms.DateInput(attrs={"type": "date"})

        self.fields["preferred_difficulty"].label = "Preferred difficulty"

        self.fields["password1"].label = "Password"
        self.fields["password1"].help_text = "Choose a strong password (at least 8 characters)."
        self.fields["password1"].widget.attrs.update({"placeholder": "Enter password"})

        self.fields["password2"].label = "Confirm password"
        self.fields["password2"].help_text = "Enter the same password again for confirmation."
        self.fields["password2"].widget.attrs.update({"placeholder": "Confirm password"})

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if not email:
            raise forms.ValidationError("Email address is required.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email address is already in use.")
        return email

    def clean_birth_date(self):
        birth_date = self.cleaned_data.get("birth_date")
        if not birth_date:
            return birth_date
        if birth_date > date.today():
            raise forms.ValidationError("Birth date cannot be in the future.")
        return birth_date


class UserUpdateForm(forms.ModelForm):
    username = forms.CharField(
        label="Username",
        required=False,
        disabled=True,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "birth_date",
            "preferred_difficulty",
        ]
        labels = {
            "first_name": "First name",
            "last_name": "Last name",
            "email": "Email address",
            "birth_date": "Birth date",
            "preferred_difficulty": "Preferred difficulty",
        }
        widgets = {
            "first_name": forms.TextInput(attrs={"placeholder": "Enter first name"}),
            "last_name": forms.TextInput(attrs={"placeholder": "Enter last name"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@example.com"}),
            "birth_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["username"].initial = self.instance.username

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip()
        if not email:
            raise forms.ValidationError("Email address is required.")
        qs = User.objects.filter(email__iexact=email)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError("This email address is already in use.")
        return email

    def clean_birth_date(self):
        birth_date = self.cleaned_data.get("birth_date")
        if birth_date and birth_date > date.today():
            raise forms.ValidationError("Birth date cannot be in the future.")
        return birth_date


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["biography", "location", "profile_picture"]
        labels = {
            "biography": "Biography",
            "location": "Location",
            "profile_picture": "Profile picture",
        }
        widgets = {
            "biography": forms.Textarea(
                attrs={
                    "placeholder": "Tell us a little about yourself",
                    "rows": 4,
                }
            ),
            "location": forms.TextInput(
                attrs={
                    "placeholder": "Enter your location",
                }
            ),
        }

    def clean_biography(self):
        biography = self.cleaned_data.get("biography") or ""
        if len(biography) > 500:
            raise forms.ValidationError("Biography cannot exceed 500 characters.")
        return biography