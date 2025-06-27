from django.urls import path
from .views import AuthViewSet, OTPViewSet

urlpatterns = [
    path("login/", AuthViewSet.as_view({"post": "login"}), name="login"),
    path("me/", AuthViewSet.as_view({"get": "auth_me", "patch": "auth_me_update"}), name="auth_me"),
    path("register/", AuthViewSet.as_view({"post": "register"}), name="register"),
    path("otp/verify/", OTPViewSet.as_view({"post": "otp_verify"}), name="otp_verify"),
    path("otp/new/", AuthViewSet.as_view({"post": "get_new_otp"}), name="get_new_otp"),
]