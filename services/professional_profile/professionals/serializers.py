
from rest_framework import serializers
from .models import Professional


class ProfessionalSerializer(serializers.ModelSerializer):

    class Meta:
        model = Professional
        fields = '__all__'
        read_only_fields = [
            'id',
            'user_id',
            'status',
            'rejection_reason',
            'is_active',
            'created_at',
            'updated_at'
        ]

    def validate(self, data):
        budget_min = data.get('budget_min')
        budget_max = data.get('budget_max')

        if budget_min is not None and budget_max is not None:
            if budget_min > budget_max:
                raise serializers.ValidationError(
                    "Le budget minimum ne peut pas dépasser le budget maximum."
                )

        return data