
from rest_framework import serializers
from .models import Category, ProfessionalDirectory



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
            'id',
            'name',
            'description',
            'is_active',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
