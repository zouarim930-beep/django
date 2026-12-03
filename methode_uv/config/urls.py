from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from AccountApp import views as account_views
from AppointmentApp import views as appointment_views

urlpatterns = [
    # Dashboard / Accueil
    path("", appointment_views.home, name="home"),

    # Rendez-vous
    path("appointments/", appointment_views.appointment_list, name="appointment_list"),
    path("appointments/new/", appointment_views.appointment_create, name="appointment_create"),
    path(
        "appointments/<int:pk>/status/<str:status>/",
        appointment_views.appointment_update_status,
        name="appointment_update_status",
    ),

    # Médecins
    path("doctors/", account_views.doctor_list, name="doctor_list"),

    # Patients
    path("patients/", account_views.patient_list, name="patient_list"),
    path("patients/new/", account_views.patient_create, name="patient_create"),

    # Administration Django
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
