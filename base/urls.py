from django.urls import path
from drf_yasg import openapi
from .views import ChampionshipViewSet
from django.urls import path

urlpatterns = [
    path('championship/', ChampionshipViewSet.as_view({"get": "get_championship_list"}), name='championship'),
    path('championship/<int:pk>/', ChampionshipViewSet.as_view({"get": "get_championship_detail"}), name='championship'),
]
