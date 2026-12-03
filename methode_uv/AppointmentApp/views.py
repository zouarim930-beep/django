from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from AccountApp.models import Doctor, Patient, Specialty
from .forms import AppointmentForm
from .models import Appointment


def home(request):
    """Tableau de bord principal du cabinet médical."""
    total_doctors = Doctor.objects.count()
    total_patients = Patient.objects.count()
    total_appointments = Appointment.objects.count()
    confirmed_appointments = Appointment.objects.filter(
        status=Appointment.Status.CONFIRMED
    ).count()
    pending_appointments = Appointment.objects.filter(
        status=Appointment.Status.PENDING
    ).count()
    upcoming_appointments = (
        Appointment.objects.filter(appointment_date__gte=timezone.now())
        .select_related("doctor", "patient")
        .prefetch_related("doctor__specialties")
        .order_by("appointment_date")[:6]
    )
    doctors = Doctor.objects.prefetch_related("specialties")[:4]
    specialties_count = Specialty.objects.count()
    return render(
        request,
        "home.html",
        {
            "total_doctors": total_doctors,
            "total_patients": total_patients,
            "total_appointments": total_appointments,
            "confirmed_appointments": confirmed_appointments,
            "pending_appointments": pending_appointments,
            "specialties_count": specialties_count,
            "upcoming_appointments": upcoming_appointments,
            "doctors": doctors,
        },
    )


def appointment_list(request):
    """Liste complète des rendez-vous avec compteurs par statut."""
    appointments = (
        Appointment.objects.select_related("doctor", "patient")
        .prefetch_related("doctor__specialties")
        .order_by("-appointment_date")
    )
    return render(
        request,
        "appointments.html",
        {
            "appointments": appointments,
            "total_count": appointments.count(),
            "confirmed_count": appointments.filter(
                status=Appointment.Status.CONFIRMED
            ).count(),
            "pending_count": appointments.filter(
                status=Appointment.Status.PENDING
            ).count(),
            "cancelled_count": appointments.filter(
                status=Appointment.Status.CANCELLED
            ).count(),
        },
    )


def appointment_create(request):
    """Création d'un rendez-vous avec pré-sélection optionnelle médecin/patient."""
    if request.method == "POST":
        form = AppointmentForm(request.POST, request.FILES)
        if form.is_valid():
            appointment = form.save()
            messages.success(
                request,
                f"Rendez-vous réservé avec succès pour {appointment.patient} !",
            )
            return redirect("appointment_list")
    else:
        initial = {}
        doctor_id = request.GET.get("doctor")
        patient_id = request.GET.get("patient")
        if doctor_id and doctor_id.isdigit():
            initial["doctor"] = doctor_id
        if patient_id and patient_id.isdigit():
            initial["patient"] = patient_id
        form = AppointmentForm(initial=initial)
    return render(request, "appointment_form.html", {"form": form})


@require_POST
def appointment_update_status(request, pk, status):
    """Met à jour rapidement le statut d'un rendez-vous depuis le planning."""
    appointment = get_object_or_404(Appointment, pk=pk)
    valid_statuses = {choice[0] for choice in Appointment.Status.choices}
    if status in valid_statuses:
        appointment.status = status
        appointment.save(update_fields=["status", "updated_at"])
        messages.success(
            request,
            f"Statut mis à jour : {appointment.get_status_display()}.",
        )
    return redirect(request.META.get("HTTP_REFERER", "appointment_list"))
