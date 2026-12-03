from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Doctor, Patient, Specialty
from .forms import PatientForm

def doctor_list(request):
    doctors = Doctor.objects.prefetch_related("specialties").all()
    specialties = Specialty.objects.all()
    return render(request, "doctors.html", {
        "doctors": doctors,
        "specialties": specialties,
    })

def patient_list(request):
    patients = Patient.objects.all().order_by("-date_joined")
    return render(request, "patients.html", {
        "patients": patients,
    })

def patient_create(request):
    if request.method == "POST":
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save()
            messages.success(request, f"Patient {patient.get_full_name()} créé avec succès !")
            return redirect("patient_list")
    else:
        form = PatientForm()
    return render(request, "patient_form.html", {"form": form})
