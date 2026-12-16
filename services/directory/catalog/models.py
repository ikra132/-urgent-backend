
import uuid
from django.db import models
from django.utils import timezone


class Category(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class ProfessionalDirectory(models.Model):
    id = models.UUIDField(
        primary_key=True,
        editable=False
    )

    full_name = models.CharField(max_length=150)
    category_id = models.UUIDField()
    city = models.CharField(max_length=100)
    budget_min = models.PositiveIntegerField()
    budget_max = models.PositiveIntegerField()
    experience_years = models.PositiveIntegerField(default=0)
    phone = models.CharField(max_length=20)
    description = models.TextField()
    availability = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=20)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.full_name


class ProcessedEvent(models.Model):
    event_id = models.UUIDField(unique=True)
    event_type = models.CharField(max_length=100)
    processed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event_type} - {self.event_id}"


class Review(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    professional = models.ForeignKey(
        ProfessionalDirectory,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    # Facultatif : les visiteurs peuvent publier anonymement.
    customer_id = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        default=None
    )

    rating = models.PositiveSmallIntegerField()
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Avis {self.rating}/5 - {self.professional.full_name}"

    class Meta:
        ordering = ["-created_at"]

    def clean(self):
        from django.core.exceptions import ValidationError

        if not 1 <= self.rating <= 5:
            raise ValidationError({
                "rating": "La note doit être comprise entre 1 et 5."
            })
