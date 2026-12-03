from django.core.exceptions import ValidationError
from django.utils import timezone


def validate_past_date(value):
    """Refuse une date égale ou postérieure à la date du jour."""
    if value >= timezone.localdate():
        raise ValidationError(
            "La date doit être antérieure à la date du jour.",
            code="date_not_past",
        )
