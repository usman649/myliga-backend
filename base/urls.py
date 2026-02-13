from django.urls import path
from drf_yasg import openapi
from .views import ChampionshipViewSet, OrderCreateViewSet
from django.urls import path

urlpatterns = [
    path('championship/', ChampionshipViewSet.as_view({"get": "get_championship_list"}), name='championship'),
    path('championship/<int:pk>/', ChampionshipViewSet.as_view({"get": "get_championship_detail"}), name='championship'),
    path('order/', OrderCreateViewSet.as_view({"post": "post"}), name='order-create'),
]
