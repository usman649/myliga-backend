from django.urls import path
from .views import AuthViewSet, OTPViewSet, FCMTokenViewSet

urlpatterns = [
    path("login/", AuthViewSet.as_view({"post": "login"}), name="login"),
    path("me/", AuthViewSet.as_view({"get": "auth_me", "patch": "auth_me_update"}), name="auth_me"),
    path("register/", AuthViewSet.as_view({"post": "register"}), name="register"),
    path("otp/verify/", OTPViewSet.as_view({"post": "otp_verify"}), name="otp_verify"),
    path("otp/new/", AuthViewSet.as_view({"post": "get_new_otp"}), name="get_new_otp"),
    path("fcm/token/", FCMTokenViewSet.as_view({"patch": "fcm_token", "delete": "fcmtoken_delete"}), name="fcm_token"),
    path("user/role/",AuthViewSet.as_view({"get": "get_user_role"}), name="get_user_role"),

]