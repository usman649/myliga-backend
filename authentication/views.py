from rest_framework import status
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer, OTPVerifySerializer, NewOtpSerializer
from .utils import otp_code_generator
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .models import User, OTP
from django.db.models import Q
from django.contrib.auth.hashers import check_password, make_password
from rest_framework_simplejwt.tokens import RefreshToken
from datetime import timedelta, datetime
from utils.send_notification import send_notification



class AuthViewSet(ViewSet):
    @swagger_auto_schema(
            operation_summary="Get new OTP code",
            operation_description="Get new OTP code",
            request_body=NewOtpSerializer(),
            responses={201: openapi.Response("OTP code sent")},
            tags=["Auth"]
    )
    def get_new_otp(self, request):
        serializer = NewOtpSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        user = User.objects.filter(telegram_id=serializer.validated_data.get("telegram_id")).first()
        if not user:
            raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)
        
        otp = OTP.objects.filter(user_id=user.id).last()
        if otp and otp.is_used is False and otp.expire_at > datetime.now():
            raise CustomApiException(error_code=ErrorCodes.OTP_NOT_EXPIRED)
                
        if otp:
            otp.delete()

        otp_create = OTP.objects.create(
            user=user,
            otp_code=otp_code_generator(),
            expire_at=datetime.now() + timedelta(minutes=5)
        )

        return Response(data={"result": otp_create.otp_code, "ok": True}, status=status.HTTP_201_CREATED)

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
        
        otp = OTP.objects.filter(otp_code=serializer.validated_data.get("otp_code")).first()
        if not otp: 
            raise CustomApiException(error_code=ErrorCodes.OTP_NOT_FOUND)
        
        if otp.is_used is True or otp.expire_at < datetime.now():
            raise CustomApiException(error_code=ErrorCodes.OTP_EXPIRED)
        
        user = User.objects.filter(id=otp.user.id).first()
        if not user:
            raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)
        
        refresh = RefreshToken.for_user(user)
        access_token = refresh.access_token
        user.save()

        otp.delete()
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
    
    @swagger_auto_schema(
            operation_summary="Auth me update",
            operation_description="Auth me update",
            request_body=UserSerializer(),
            responses={200: UserSerializer()},
            tags=["Auth"]
    )
    def auth_me_update(self, request):
        user = User.objects.filter(id=request.user.id).first()
        if not user:
            raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)

        serializer = UserSerializer(user, data=request.data, partial=True, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        serializer.save()
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Register",
        operation_description="Register",
        request_body=RegisterSerializer(),
        responses={201: UserSerializer()},
        tags=["Auth"]
    )
    def register(self, request):
        serializer = RegisterSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        user = User.objects.filter(phone_number=serializer.validated_data.get("phone_number")).first()
        if user:
            raise CustomApiException(error_code=ErrorCodes.ALREADY_EXISTS)
        
        user = User.objects.create(
            full_name=serializer.validated_data.get("full_name"),
            phone_number=serializer.validated_data.get("phone_number"),
            telegram_id=serializer.validated_data.get("telegram_id")
        )

        otp = OTP.objects.create(
            user=user,
            otp_code=otp_code_generator(),
            expire_at=datetime.now() + timedelta(minutes=5)
        )

        return Response(data={"result": otp.otp_code, "ok": True}, status=status.HTTP_201_CREATED)

        
    
class OTPViewSet(ViewSet):
    @swagger_auto_schema(
        operation_summary="OTP verification",
        operation_description="OTP verification",
        request_body=OTPVerifySerializer(),
        responses={200: "User verified"},
        tags=["OTP"]
    )
    def otp_verify(self, request):
        data = request.data
        serializer = OTPVerifySerializer(data=data, context={"request": request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        otp = OTP.objects.filter(otp_key=data.get("otp_key"), resend=False).first()
        if not otp:
            raise CustomApiException(error_code=ErrorCodes.OTP_KEY_NOT_FOUND)

        otp.count_attempts += 1
        otp.save(update_fields=["count_attempts"])
        if otp.otp_code != data.get("otp_code"):
            raise CustomApiException(error_code=ErrorCodes.INCORRECT_OTP)

        if otp.expire_at < datetime.now() - timedelta(minutes=1):
            raise CustomApiException(error_code=ErrorCodes.OTP_EXPIRED)

        if otp.count_attempts > 2:
            raise CustomApiException(error_code=ErrorCodes.OTP_ATTEMPTS_LIMITE)

        otp_check = OTP.objects.filter(otp_key=data.get("otp_key")).first()
        if not otp_check:
            raise CustomApiException(error_code=ErrorCodes.INVALID_TOKEN)

        if not otp_check.user:
            raise CustomApiException(ErrorCodes.USER_DOES_NOT_EXIST)

        otp_check.user.is_verified = True
        otp_check.user.save(update_fields=["is_verified"])

        all_otp = OTP.objects.filter(user_id=otp_check.user.id)
        all_otp.delete()

        refresh = RefreshToken.for_user(otp_check.user)
        access_token = str(refresh.access_token)
        return Response(data={"result": {"access_token": access_token, "refresh_token": str(refresh)}, "ok": True},
                        status=status.HTTP_200_OK)


