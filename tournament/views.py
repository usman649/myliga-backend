from rest_framework.viewsets import ViewSet
from rest_framework import status
from rest_framework.response import Response
from .models import Championship
from drf_yasg.utils import swagger_auto_schema
from .serializers import ChampionshipSerializer
from exceptions.error_exceptions import CustomApiException
from exceptions.error_messages import ErrorCodes
from .serializers import ClubSerializer, ClubDetailSerializer
from .models import Club
from drf_yasg import openapi
from base.serializers import PaginationSerializer
from .paginations.get_clubs import get_clubs_paginator


class ChampionshipViewSet(ViewSet):
    @swagger_auto_schema(
            operation_summary="Create championship",
            operation_description="Create championship",
            request_body=ChampionshipSerializer(),
            responses={201: ChampionshipSerializer()},
            tags=["Championship"]
    )
    def create_championship(self, request):
        serializer = ChampionshipSerializer(data=request.data, context={'request': request})
        if not serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=serializer.errors)

        serializer.save()
        return Response(data={"result": serializer.data}, status=status.HTTP_201_CREATED)
    

class ClubViewSet(ViewSet):
    @swagger_auto_schema(
        operation_summary="Clubs list",
        operation_description="Clubs list",
        manual_parameters=[
            openapi.Parameter(
                name='page', in_=openapi.IN_QUERY, description='Page', type=openapi.TYPE_INTEGER),
            openapi.Parameter(
                name='page_size', in_=openapi.IN_QUERY, description='Page size', type=openapi.TYPE_INTEGER),
        ],
        responses={200: ClubSerializer(many=True)},
        tags=["Club"]
    )
    def list_clubs(self, request):
        param_serializer = PaginationSerializer(data=request.query_params, context={"request": request})
        if not param_serializer.is_valid():
            raise CustomApiException(error_code=ErrorCodes.VALIDATION_FAILED, message=param_serializer.errors)
        
        clubs = Club.objects.all()
        return Response(data={"result": get_clubs_paginator(response_data=clubs,
                                                            page=param_serializer.validated_data.get("page"),
                                                            page_size=param_serializer.validated_data.get("page_size"),
                                                            context={"request": request}), "ok": True}, status=status.HTTP_200_OK)
    
    @swagger_auto_schema(
        operation_summary="Club details",
        operation_description="Club details",
        responses={200: ClubDetailSerializer()},
        tags=["Club"]
    )
    def club_details(self, request, pk):
        club = Club.objects.filter(id=pk).first()
        if not club:
            raise CustomApiException(error_code=ErrorCodes.NOT_FOUND, message="Club not found")
        
        serializer = ClubDetailSerializer(club, context={"request": request})
        return Response(data={"result": serializer.data, "ok": True}, status=status.HTTP_200_OK)
    
