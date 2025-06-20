from django.urls import path
from .views import ClubViewSet

urlpatterns = [
    path("clubs/", ClubViewSet.as_view({"get": "list_clubs", "post": "create_club"}), name="club_actions"),
    path("clubs/<int:pk>/", ClubViewSet.as_view({"get": "club_details"}), name="club_detail"),
]