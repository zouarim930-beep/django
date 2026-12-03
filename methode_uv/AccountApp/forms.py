from django import forms
from .models import Patient

class PatientForm(forms.ModelForm):
    first_name = forms.CharField(label="Prénom", max_length=50, widget=forms.TextInput(attrs={"class": "form-control"}))
    last_name = forms.CharField(label="Nom", max_length=50, widget=forms.TextInput(attrs={"class": "form-control"}))
    email = forms.EmailField(label="Email", required=False, widget=forms.EmailInput(attrs={"class": "form-control"}))

    class Meta:
        model = Patient
        fields = ["first_name", "last_name", "email", "national_id", "phone", "birth_date"]
        widgets = {
            "national_id": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: 12345678 (8 chiffres)", "maxlength": "8"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ex: 22334455 (8 chiffres)", "maxlength": "8"}),
            "birth_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }

    def save(self, commit=True):
        patient = super().save(commit=False)
        # Generate unique username from first/last name or CIN
        patient.username = f"pat_{self.cleaned_data['national_id']}"
        if commit:
            patient.save()
        return patient
