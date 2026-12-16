
from rest_framework import serializers

from .models import ModerationRequest, ModerationDecision


class ModerationDecisionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ModerationDecision
        fields = [
            "id",
            "admin_id",
            "decision",
            "reason",
            "created_at",
        ]
        read_only_fields = fields


class ModerationRequestSerializer(serializers.ModelSerializer):
    decisions = ModerationDecisionSerializer(many=True, read_only=True)

    class Meta:
        model = ModerationRequest
        fields = [
            "id",
            "professional_id",
            "status",
            "created_at",
            "updated_at",
            "decisions",
        ]
        read_only_fields = fields


class DecisionInputSerializer(serializers.Serializer):
    reason = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
    )
