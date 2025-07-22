from django.urls import path
from .views import ClubViewSet, ChampionshipViewSet, MatchViewSet, NotificationViewSet

urlpatterns = [
    path("clubs/", ClubViewSet.as_view({"get": "list_clubs", "post": "create_club"}), name="club_get_create"),
    path("clubs/<int:pk>/", ClubViewSet.as_view({"get": "club_details", "patch": "club_update"}), name="club_actions"),
    path("championships/", ChampionshipViewSet.as_view({"get": "list_championships", "post": "create_championship"}), name="championship_actions"),
    path("championships/<int:pk>/", ChampionshipViewSet.as_view({"get": "championship_details", "patch": "update_championship"}), name="championship_detail"),
    path("clubs/<int:pk>/members/", ClubViewSet.as_view({"get": "club_members"}), name="club_members"),
    path("clubs/<int:pk>/matches/", ClubViewSet.as_view({"get": "club_matches"}), name="club_matches"),
    path("clubs/<int:pk>/championships/", ClubViewSet.as_view({"get": "club_championships"}), name="club_championships"),
    path("clubs/my/", ClubViewSet.as_view({"get": "my_clubs"}), name="my_clubs"),
    path("championships/my/", ChampionshipViewSet.as_view({"get": "my_championships"}), name="my_championships"),
    path("nearby/match/", MatchViewSet.as_view({"get": "nearby_match"}), name="nearby_match"),
    path("championships/<int:pk>/matches/", ChampionshipViewSet.as_view({"get": "championship_matches", "post": "create_match"}), name="championship_matches"),
    path("matches/<int:pk>/", MatchViewSet.as_view({"patch": "update_match"}), name="update_match"),
    path("championships/formats/<int:pk>/", ChampionshipViewSet.as_view({"get": "chamionship_format"}), name="chamionship_format"),
    path("championships/<int:pk>/clubs/", ChampionshipViewSet.as_view({"get": "championship_clubs"}), name="championship_clubs"),
    path("championships/<int:pk>/tables/", ChampionshipViewSet.as_view({"get": "championship_clubs_table"}), name="championship_clubs_table"),
    path("notifications/", NotificationViewSet.as_view({"get": "notifications_list"}), name="notifications_list"),
    path("clubs/<int:pk>/join/", ClubViewSet.as_view({"post": "uset_to_club_request"}), name="uset_to_club_request"),
    path("championships/<int:pk>/join/", ChampionshipViewSet.as_view({"post": "club_to_championship_request"}), name="club_to_championship_request"),
    path("clubs/join-requests/<int:pk>/", ClubViewSet.as_view({"put": "user_to_club_request_update"}), name="user_to_club_request_update"),
    path("championships/join-requests/<int:pk>/", ChampionshipViewSet.as_view({"put": "club_to_championship_request_update"}), name="club_to_championship_request_update"),
    path("clubs/admin/", ClubViewSet.as_view({"get": "admin_clubs_list"}), name="admin_clubs_list"),
    path("clubs/<int:pk>/leave/", ClubViewSet.as_view({"post": "club_leave"}), name="club_leave"),
    path("clubs/<int:pk>/user-remove/", ClubViewSet.as_view({"post": "club_user_remove"}), name="club_user_remove"),
    path("championships/<int:pk>/club-remove/", ChampionshipViewSet.as_view({"post": "championship_club_remove"}), name="championship_club_remove"),
    path("championships")
]