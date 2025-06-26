from rest_framework import status
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .serializers import LoginSerializer, RegisterSerializer, UserSerializer, OTPVerifySerializer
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

        user = User.objects.filter(
            Q(email=serializer.validated_data.get("email")) | Q(phone_number=serializer.validated_data.get("phone_number")),
            is_verified=True).first()
        if user:
            raise CustomApiException(error_code=ErrorCodes.ALREADY_EXISTS)

        user_none = User.objects.filter(
            Q(email=serializer.validated_data.get("email")) | Q(phone_number=serializer.validated_data.get("phone_number")),
            is_verified=False).first()

        if user_none is None:
            user_save = serializer.save()
            if user_save.id is None:
                raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)

            otp_code = otp_code_generator()
            otp = OTP.objects.create(user_id=user_save.id, otp_code=otp_code, resend=False)
            otp.expire_at = otp.created_at + timedelta(minutes=1)
            otp.save()
            message = (
                f' Project: Champ-planner \nuser: {user_save.id} \nphone_number: {user_save.phone_number}\ncode: {otp.otp_code} '
                f'\notp_key: {otp.otp_key} '
                f'\nReset: {otp.resend}'
                f'\nexpires: {otp.expire_at}')
            send_notification(message)
            # fcm_token = FcmToken.objects.create(cusomer=customer_save, fcm_token=request.data.get("device_id", ""))
            # fcm_token.save()
            return Response(data={"result": {"otp_key": otp.otp_key}, "ok": True}, status=status.HTTP_201_CREATED)

        serializer_user = UserSerializer(user_none, data=serializer.validated_data, partial=True,
                                                 context={"request": request})
        if not serializer_user.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer_user.errors)

        serializer_user.save()
        all_otp = OTP.objects.filter(user_id=user_none.id)
        last_otp = all_otp.order_by("-created_at").first()
        if len(all_otp) >= 3 and last_otp.created_at > datetime.now() - timedelta(hours=12):
            raise CustomApiException(error_code=ErrorCodes.ATTEMPT_ALREADY_EXISTS,
                                     time=last_otp.created_at + timedelta(hours=12))

        if user_none.id is None:
            raise CustomApiException(error_code=ErrorCodes.USER_DOES_NOT_EXIST)

        otp_code = otp_code_generator()
        otp = OTP.objects.create(user_id=user_none.id, otp_code=otp_code, resend=False)
        otp.expire_at = otp.created_at + timedelta(minutes=1)
        otp.save()

        latest_otp = all_otp.order_by("-created_at").exclude(otp_key=otp.otp_key).first()
        if latest_otp and latest_otp.created_at < datetime.now() - timedelta(hours=12) and len(all_otp) >= 2:
            all_otp.exclude(otp_key=otp.otp_key).delete()

        message = (
            f' Project: Champ-planner \nuser: {user_none.id} \nphone_number: {user_none.phone_number}\ncode: {otp.otp_code} '
            f'\notp_key: {otp.otp_key} '
            f'\nReset: {otp.resend}'
            f'\nexpires: {otp.expire_at}')
        send_notification(message)
        # fcm_token = FcmToken.objects.create(cusomer=customer_none, fcm_token=request.data.get("device_id", ""))
        # fcm_token.save()
        return Response(data={"result": {"otp_key": otp.otp_key}, 'ok': True}, status=status.HTTP_201_CREATED)
    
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


