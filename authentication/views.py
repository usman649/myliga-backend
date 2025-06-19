from rest_framework import status
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .serializers import LoginSerializer
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .models import User
from django.db.models import Q
from .serializers import UserSerializer
from django.contrib.auth.hashers import check_password, make_password
from rest_framework_simplejwt.tokens import RefreshToken



class AuthViewSet(ViewSet):
    @swagger_auto_schema(
        operation_summary="User login",
        operation_description="User login",
        request_body=LoginSerializer(),
        responses={200: LoginSerializer()},
        tags=["Auth"]
    )
    def login(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)
        
        user = User.objects.filter(Q(email=serializer.validated_data.get("email")) | Q(
            phone_number=serializer.validated_data.get("phone_number"))).first()
        if not user:
            raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)
        
        if check_password(serializer.validated_data.get("password"), user.password) is False:
            raise CustomApiException(error_code=ErrorCodes.INCORRECT_PASSWORD)
        
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        user.save()

        return Response(data={"result": {"access_token": str(access_token), "refresh_token": str(refresh)}, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Auth me",
        operation_description="Auth me",
        responses={200: UserSerializer()},
        tags=["Auth"]
    )
    def auth_me(self, request):
        user = User.objects.filter(id=request.user.id).first()
        if not user:
            raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)
        
        serializer = UserSerializer(user, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
