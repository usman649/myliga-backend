from rest_framework.viewsets import ViewSet
from .serializers import RegionSerializer, TownSerializer, NewsSerializer, EventSerializer
from .models import Region, Town, News, Event
from rest_framework.response import Response
from rest_framework import status
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes

class BaseViewSet(ViewSet):
    pass