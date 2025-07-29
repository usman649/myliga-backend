from django.urls import path
from .views import NewsViewSet, BaseViewSet, NotificationViewSet 

urlpatterns = [
    path("news/", NewsViewSet.as_view({"get": "list_news"}), name="list_news"),
    path("news/<int:pk>/", NewsViewSet.as_view({"get": "news_detail"}), name="news_detail"),
    path("logos/", BaseViewSet.as_view({"get": "list_logo"}), name="list_logo"),
    path("regions/", BaseViewSet.as_view({"get": "regions_list"}), name="regions_list"),
    path("regions/<int:pk>/towns/", BaseViewSet.as_view({"get": "region_towns_list"}), name="region_towns_list"),
    path("towns/", BaseViewSet.as_view({"get": "towns_list"}), name="towns_list"),
    path("logos/championships/", BaseViewSet.as_view({"get": "championship_logos_list"}), name="championship_logos_list"),
    path("notifications/", NotificationViewSet.as_view({"get": "notifications_list"}), name="notifications_list"),
]