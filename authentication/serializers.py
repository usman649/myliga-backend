from django.contrib.auth.hashers import make_password
from rest_framework import serializers
from .models import User, FcmToken
from .utils import validate_number
from django.contrib.auth.hashers import make_password


class FCMTokenDeleteSerializer(serializers.Serializer):
    device_id = serializers.CharField(max_length=300, required=True)


class FCMTokenRequestSerializer(serializers.Serializer):
    fcm_token = serializers.CharField(max_length=300, required=True)
    device_id = serializers.CharField(max_length=300, required=True)


class FCMTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = FcmToken
        fields = (
            "id",
            "user",
            "device_id",
            "fcm_token",
        )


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
            'image',
            'birth_date',
            'region_choices',
            'gender',
            'role',
            'weight',
            'degree',
            'trainer'
        )
class UserGetSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=True)
    full_name = serializers.CharField(required=True)

class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "telegram_id",
            "full_name",
            "phone_number",
        )



class OTPVerifySerializer(serializers.Serializer):
    otp_key = serializers.UUIDField()
    otp_code = serializers.IntegerField()