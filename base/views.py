from rest_framework.viewsets import ViewSet
from .serializers import RegionSerializer, TownSerializer, NewsSerializer, EventSerializer, PaginationSerializer, LogoSerializer, \
    ChampionshipLogoSerializer, NotificationSerializer
from .models import Region, Town, News, Event, Logo, ChampionshipLogo, Notification
from rest_framework.response import Response
from rest_framework import status
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from .paginations.get_news import get_news_paginator
from .paginations.get_notifications import get_notifications_paginator

class NewsViewSet(ViewSet):
    @swagger_auto_schema(
        operation_summary="News list",
        operation_description="News list",
        manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
        ],
        responses={200: NewsSerializer(many=True)},
        tags=["News"]
    )
    def list_news(self, request):
        param_serializer = PaginationSerializer(data=request.query_params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        news = News.objects.filter(is_active=True)
        return Response(data={"result": get_news_paginator(response_data=news,
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        operation_summary="News detail",
        operation_description="News detail",
        responses={200: NewsSerializer()},
        tags=["News"]
    )
    def news_detail(self, request, pk):
        news = News.objects.filter(id=pk, is_active=True).first()
        if not news:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        serializer = NewsSerializer(news, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    

class BaseViewSet(ViewSet):
    @swagger_auto_schema(
        operation_summary="Logo list",
        operation_description="Logo list",
        responses={200: LogoSerializer(many=True)},
        tags=["Logo"]
    )
    def list_logo(self, request):
        logos = Logo.objects.filter(is_active=True)
        serializer = LogoSerializer(logos, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Regions list",
        operation_description="Regions list",
        responses={200: RegionSerializer(many=True)},
        tags=["Region"]
    )
    def regions_list(self, request):
        regions = Region.objects.all()
        serializer = RegionSerializer(regions, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
            operation_summary="Region towns list",
            operation_description="Region towns list",
            responses={200: TownSerializer(many=True)},
            tags=["Region"]
    )
    def region_towns_list(self, request, pk):
        region = Region.objects.filter(id=pk).first()
        if not region:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND)
        
        towns = Town.objects.filter(region_id=pk)
        serializer = TownSerializer(towns, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Towns list",
        operation_description="Towns list",
        responses={200: TownSerializer(many=True)},
        tags=["Town"]
    )
    def towns_list(self, request):
        towns = Town.objects.all()
        serializer = TownSerializer(towns, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Championship logos list",
        operation_description="Championship logos list",
        responses={200: ChampionshipLogoSerializer(many=True)},
        tags=["Logo"]
    )
    def championship_logos_list(self, request):
        logos = ChampionshipLogo.objects.filter(is_active=True)
        serializer = ChampionshipLogoSerializer(logos, many=True, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)

class NotificationViewSet(ViewSet):
    #TODO: need to add filter by status
    @swagger_auto_schema(
        operation_summary="Notifications list",
        operation_description="Notifications list",
        manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
        ],
        responses={200: NotificationSerializer(many=True)},
        tags=["Notification"]
    )
    def notifications_list(self, request):
        param_serializer = PaginationSerializer(data=request.query_params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        notifications = Notification.objects.filter(user_id=request.user.id).order_by('-created_at')
        return Response(data={"result": get_notifications_paginator(response_data=notifications,
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)

    