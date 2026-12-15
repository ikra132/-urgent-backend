
from rest_framework import serializers
from .models import Category, ProfessionalDirectory, Review


class ProfessionalDirectorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProfessionalDirectory
        fields = [
            "id",
            "full_name",
            "category_id",
            "city",
            "budget_min",
            "budget_max",
            "experience_years",
            "phone",
            "description",
            "availability",
            "is_active",
            "status",
            "updated_at",
        ]
        read_only_fields = fields


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = [
            "id",
            "professional",
            "customer_id",
            "rating",
            "comment",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "professional",
            "customer_id",
            "created_at",
        ]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError(
                "La note doit être comprise entre 1 et 5."
            )
        return value

    def validate_comment(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                "Le commentaire ne peut pas être vide."
            )
        return value
