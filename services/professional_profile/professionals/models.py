

import uuid
from django.db import models


class Professional(models.Model):

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    # Identification
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user_id = models.PositiveBigIntegerField()

    # Informations du professionnel
    full_name = models.CharField(max_length=150)
    category_id = models.UUIDField()
    city = models.CharField(max_length=100)

    budget_min = models.PositiveIntegerField()
    budget_max = models.PositiveIntegerField()

    experience_years = models.PositiveIntegerField(default=0)
    phone = models.CharField(max_length=20)

    description = models.TextField()
    availability = models.BooleanField(default=False)

    # Gestion du profil
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    rejection_reason = models.TextField(
        blank=True,
        default=""
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.full_name


class ProcessedEvent(models.Model):
    event_id = models.UUIDField(
        unique=True,
        primary_key=True
    )
    event_type = models.CharField(max_length=100)
    processed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.event_type} - {self.event_id}"


