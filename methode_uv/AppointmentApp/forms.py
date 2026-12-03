from django import forms
from django.utils import timezone
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ["doctor", "patient", "appointment_date", "reason", "duration_minutes", "prescription"]
        widgets = {
            "doctor": forms.Select(attrs={"class": "form-select"}),
            "patient": forms.Select(attrs={"class": "form-select"}),
            "appointment_date": forms.DateTimeInput(
                attrs={
                    "class": "form-control",
                    "type": "datetime-local",
                },
                format="%Y-%m-%dT%H:%M"
            ),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Motif de la consultation..."}),
            "duration_minutes": forms.NumberInput(attrs={"class": "form-control", "min": 10, "step": 5}),
            "prescription": forms.FileInput(attrs={"class": "form-control"}),
        }

    def clean_appointment_date(self):
        appointment_date = self.cleaned_data.get("appointment_date")
        if appointment_date and appointment_date <= timezone.now():
            raise forms.ValidationError("La date du rendez-vous doit être postérieure à la date et l'heure actuelles.")
        return appointment_date
