

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .events.publisher import publish_event
from .models import ModerationRequest, ModerationDecision
from .serializers import (
    ModerationRequestSerializer,
    DecisionInputSerializer,
)
from .permissions import IsAdminRole


class ModerationRequestListView(generics.ListAPIView):
    serializer_class = ModerationRequestSerializer
    permission_classes = [IsAdminRole]

    def get_queryset(self):
        return ModerationRequest.objects.all().order_by("-created_at")


class ModerationRequestDetailView(generics.RetrieveAPIView):
    queryset = ModerationRequest.objects.all()
    serializer_class = ModerationRequestSerializer
    permission_classes = [IsAdminRole]


class ModerationDecisionView(APIView):
    permission_classes = [IsAdminRole]
    decision_type = None

    def post(self, request, pk):
        input_serializer = DecisionInputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        reason = input_serializer.validated_data.get("reason", "")

        if (
            self.decision_type == ModerationDecision.Decision.REJECTED
            and not reason.strip()
        ):
            return Response(
                {"reason": "Le motif du refus est obligatoire."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            moderation_request = get_object_or_404(
                ModerationRequest.objects.select_for_update(),
                pk=pk,
            )

            if moderation_request.status != ModerationRequest.Status.PENDING:
                return Response(
                    {"detail": "This request has already been reviewed."},
                    status=status.HTTP_409_CONFLICT,
                )

            ModerationDecision.objects.create(
                request=moderation_request,
                admin_id=request.user.id,
                decision=self.decision_type,
                reason=reason,
            )

            moderation_request.status = self.decision_type
            moderation_request.save(
                update_fields=["status", "updated_at"]
            )

            event_data = {
                "id": str(moderation_request.professional_id),
                "status": self.decision_type,
                "is_active": (
                    self.decision_type
                    == ModerationRequest.Status.APPROVED
                ),
                "reason": reason,
                "admin_id": request.user.id,
            }

            transaction.on_commit(
                lambda: publish_event(
                    "ProfessionalModerationDecided",
                    event_data,
                )
            )

        return Response(
            {
                "detail": "Decision recorded successfully.",
                "request": ModerationRequestSerializer(
                    moderation_request
                ).data,
            },
            status=status.HTTP_200_OK,
        )


class ApproveRequestView(ModerationDecisionView):
    decision_type = ModerationDecision.Decision.APPROVED


class RejectRequestView(ModerationDecisionView):
    decision_type = ModerationDecision.Decision.REJECTED


class ProfessionalActivationView(APIView):
    permission_classes = [IsAdminRole]
    active_value = None

    def post(self, request, pk):
        moderation_request = get_object_or_404(
            ModerationRequest,
            professional_id=pk,
        )

        if moderation_request.status != ModerationRequest.Status.APPROVED:
            return Response(
                {"detail": "Seuls les professionnels approuvés peuvent être activés ou désactivés."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        event_data = {
            "id": str(moderation_request.professional_id),
            "is_active": self.active_value,
            "admin_id": request.user.id,
        }

        try:
            publish_event("ProfessionalActivationChanged", event_data)
        except Exception:
            return Response(
                {"detail": "Impossible d'envoyer la demande. Réessayez."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(
            {
                "detail": (
                    "Professionnel réactivé."
                    if self.active_value
                    else "Professionnel désactivé."
                ),
                "professional_id": str(moderation_request.professional_id),
                "is_active": self.active_value,
            },
            status=status.HTTP_200_OK,
        )


class DeactivateProfessionalView(ProfessionalActivationView):
    active_value = False


class ReactivateProfessionalView(ProfessionalActivationView):
    active_value = True

