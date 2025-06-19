from django.urls import path
from .views import AuthViewSet

urlpatterns = [
    path("login/", AuthViewSet.as_view({"post": "login"}), name="login"),
    path("me/", AuthViewSet.as_view({"get": "auth_me"}), name="auth_me"),

]