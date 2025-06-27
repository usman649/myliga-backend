from rest_framework import serializers
from .models import User
from .utils import validate_number
from django.contrib.auth.hashers import make_password

class NewOtpSerializer(serializers.Serializer):
    telegram_id = serializers.IntegerField(required=True)
class LoginSerializer(serializers.Serializer):
    otp_code = serializers.IntegerField(required=True)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'full_name',
            'phone_number',
            'email',
            'image',
            'town',
            'birth_date',
            'field_position',
            'role',
        )

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "telegram_id",
            "full_name",
            "phone_number",
        )

    def create(self, validated_data):
        validated_data["password"] = make_password(validated_data["password"])
        return super().create(validated_data)
    
class OTPVerifySerializer(serializers.Serializer):
    otp_key = serializers.UUIDField()
    otp_code = serializers.IntegerField()