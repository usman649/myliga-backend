from django.urls import path
from drf_yasg import openapi
from .views import (
    ChampionshipViewSet,
    OrderCreateViewSet,
    NewsViewSet,
    TournamentViewSet,
    SubscriptionViewSet
)
from django.urls import path

urlpatterns = [
    path('championship/', ChampionshipViewSet.as_view({"get": "get_championship_list"}), name='championship'),
    path('championship/<int:pk>/', ChampionshipViewSet.as_view({"get": "get_championship_detail"}), name='championship'),
    path('order/', OrderCreateViewSet.as_view({"post": "post"}), name='order-create'),
    path("news/", NewsViewSet.as_view({"get": "list_news"}), name="list_news"),
    path("news/<int:pk>/", NewsViewSet.as_view({"get": "news_detail"}), name="news_detail"),
    path('tournament/',TournamentViewSet.as_view({"get": "get_tournament_list"}), name='get_tournament_list'),
    path('subscription/', SubscriptionViewSet.as_view({"get": "get_subscription_plan_list"}), name='subscription'),

]
