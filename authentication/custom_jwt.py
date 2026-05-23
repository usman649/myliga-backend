from rest_framework_simplejwt.authentication import JWTAuthentication
from exceptions.error_exeptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .models import User


class CustomJwtAuthentication(JWTAuthentication):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_model = User

    def get_user(self, validated_token):
        user_id = validated_token['user_id']

        if user_id:
            return self.user_model.objects.filter(id=user_id).first()
        raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)
