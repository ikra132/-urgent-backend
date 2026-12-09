
from django.contrib import admin
from .models import ModerationRequest, ModerationDecision


@admin.register(ModerationRequest)
class ModerationRequestAdmin(admin.ModelAdmin):
    list_display = (
        "professional_id",
        "status",
        "created_at",
        "updated_at",
    )
    list_filter = ("status", "created_at")
    search_fields = ("professional_id",)
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(ModerationDecision)
class ModerationDecisionAdmin(admin.ModelAdmin):
    list_display = (
        "request",
        "admin_id",
        "decision",
        "created_at",
    )
    list_filter = ("decision", "created_at")
    search_fields = ("request__professional_id", "admin_id")
    readonly_fields = ("id", "created_at")
