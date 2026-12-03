from django.contrib.auth.models import AbstractUser
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models

from .validators import validate_past_date


class User(AbstractUser):
    """Modèle utilisateur personnalisé : point d'extension du projet."""

    pass


class Specialty(models.Model):
    name = models.CharField("nom", max_length=100, unique=True)

    class Meta:
        verbose_name = "spécialité"
        verbose_name_plural = "spécialités"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Doctor(User):
    license_number = models.CharField(
        "numéro d'inscription à l'ordre",
        max_length=6,
        unique=True,
        validators=[MinLengthValidator(6)],
    )
    specialties = models.ManyToManyField(
        Specialty,
        related_name="doctors",
        verbose_name="spécialités",
    )

    class Meta:
        verbose_name = "médecin"
        verbose_name_plural = "médecins"

    def __str__(self):
        return f"Dr {self.get_full_name() or self.username}"


class Patient(User):
    national_id = models.CharField(
        "numéro de CIN",
        max_length=8,
        unique=True,
        validators=[
            RegexValidator(r"^\d{8}$", "Le CIN doit contenir exactement 8 chiffres."),
        ],
    )
    phone = models.CharField(
        "téléphone",
        max_length=8,
        validators=[
            RegexValidator(
                r"^\d{8}$", "Le téléphone doit contenir exactement 8 chiffres."
            ),
        ],
    )
    # Méthode 1 de l'énoncé : validator dédié attaché au champ
    birth_date = models.DateField(
        "date de naissance",
        validators=[validate_past_date],
    )

    class Meta:
        verbose_name = "patient"
        verbose_name_plural = "patients"

    def __str__(self):
        return self.get_full_name() or self.username
from django.core.exceptions import ValidationError
from django.utils import timezone


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "En attente"
        CONFIRMED = "confirmed", "Confirmé"
        CANCELLED = "cancelled", "Annulé"
        DONE = "done", "Terminé"

    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name="patient",
    )
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="appointments",
        verbose_name="médecin",
    )
    specialty = models.ForeignKey(
        Specialty,
        on_delete=models.PROTECT,
        related_name="appointments",
        verbose_name="spécialité",
    )
    date_time = models.DateTimeField("date et heure")
    reason = models.TextField("motif", blank=True)
    status = models.CharField(
        "statut",
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )
    created_at = models.DateTimeField("créé le", auto_now_add=True)

    class Meta:
        verbose_name = "rendez-vous"
        verbose_name_plural = "rendez-vous"
        ordering = ["date_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["doctor", "date_time"],
                name="unique_doctor_slot",
            ),
        ]

    def clean(self):
        errors = {}
        # Le médecin doit exercer la spécialité choisie
        if self.doctor_id and self.specialty_id:
            if not self.doctor.specialties.filter(pk=self.specialty_id).exists():
                errors["specialty"] = "Ce médecin n'exerce pas cette spécialité."
        # Le rendez-vous doit être dans le futur (à la création seulement)
        if self._state.adding and self.date_time and self.date_time <= timezone.now():
            errors["date_time"] = "Le rendez-vous doit être dans le futur."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.patient} avec {self.doctor} le {self.date_time:%d/%m/%Y %H:%M}"