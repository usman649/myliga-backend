from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'first_name',
            'last_name',
            'phone_number',
            'email',
            'image',
            'town',
            'birth_date',
            'field_position',
            'role',
            'is_active'
        )