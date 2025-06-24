from django.urls import path
from .views import NewsViewSet, BaseViewSet

urlpatterns = [
    path("news/", NewsViewSet.as_view({"get": "list_news"}), name="list_news"),
    path("news/<int:pk>/", NewsViewSet.as_view({"get": "news_detail"}), name="news_detail"),
    path("logos/", BaseViewSet.as_view({"get": "list_logo"}), name="list_logo"),
]