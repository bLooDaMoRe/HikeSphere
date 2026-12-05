from django import forms
from .models import Location


class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = [
            "name",
            "country",
            "region",
            "description",
            "latitude",
            "longitude",
        ]
        labels = {
            "name": "Location name",
            "country": "Country",
            "region": "Region",
            "description": "Description",
            "latitude": "Latitude",
            "longitude": "Longitude",
        }
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Enter location name"}),
            "country": forms.TextInput(attrs={"placeholder": "Enter country"}),
            "region": forms.TextInput(attrs={"placeholder": "Enter region or mountain range"}),
            "description": forms.Textarea(
                attrs={
                    "placeholder": "Describe the location, terrain, or access notes...",
                    "rows": 4,
                }
            ),
            "latitude": forms.NumberInput(
                attrs={
                    "placeholder": "e.g. 42.6977",
                    "step": "any",
                }
            ),
            "longitude": forms.NumberInput(
                attrs={
                    "placeholder": "e.g. 23.3219",
                    "step": "any",
                }
            ),
        }

    def clean_latitude(self):
        latitude = self.cleaned_data.get("latitude")
        if latitude is not None and not (-90 <= latitude <= 90):
            raise forms.ValidationError("Latitude must be between -90 and 90.")
        return latitude

    def clean_longitude(self):
        longitude = self.cleaned_data.get("longitude")
        if longitude is not None and not (-180 <= longitude <= 180):
            raise forms.ValidationError("Longitude must be between -180 and 180.")
        return longitude