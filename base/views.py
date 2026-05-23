from drf_yasg import openapi
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ViewSet
from base.models import (
    Championship,
    SubscriptionPlan,
    Tournament,
    Order,
    News
)
from base.serializers import (
    ChampionshipSerializers,
    OrderCreateSerializer,
    NewsSerializer,
    PaginationSerializer,
    TournamentSerializer,
    SubscriptionSerializer
)
from base.paginations.get_news import get_news_paginator
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response

from exceptions.error_exeptions import CustomApiException
from exceptions.error_messages import ErrorCodes


class ChampionshipViewSet(ViewSet):

    @swagger_auto_schema(
        operation_description="Championship View",
        responses={200: ChampionshipSerializers()},
        tags=["Championship"],
    )
    def get_championship_list(self, request):
        championship = Championship.objects.all().order_by('-created_at')
        serializers = ChampionshipSerializers(championship, context={"request": request}, many=True)
        return Response(serializers.data)

    @swagger_auto_schema(
        operation_description="Championship View",
        responses={200: ChampionshipSerializers()},
        tags=["Championship"],
    )
    def get_championship_detail(self, request, pk):
        championship_id = Championship.objects.filter(id=pk).first()
        serializers = ChampionshipSerializers(championship_id, context={"request": request})
        return Response(serializers.data)


class OrderCreateViewSet(ViewSet):
    permission_classes = [IsAuthenticated]

    @swagger_auto_schema(
        operation_description="Order View",
        responses={200: OrderCreateSerializer()},
        tags=["Order"],
        request_body=OrderCreateSerializer(),
    )
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = request.user
            order_type = serializer.validated_data['order_type']
            amount = 0
            plan = None
            tournament = None

            if order_type == 'subscription':
                plan = SubscriptionPlan.objects.get(id=serializer.validated_data['plan_id'])
                amount = plan.price

            elif order_type == 'tournament':
                tournament = Tournament.objects.get(id=serializer.validated_data['tournament_id'])
                amount = tournament.entry_fee

            order = Order.objects.create(
                user=user,
                order_type=order_type,
                plan=plan,
                tournament=tournament,
                amount=amount,
                status='pending'
            )

            return Response({
                "message": "Order muvaffaqiyatli yaratildi",
                "order_id": order.id,
                "amount": order.amount,
                "status": order.status
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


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
                                                           context={"request": request}), "ok": True},
                        status=status.HTTP_200_OK)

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

class TournamentViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: TournamentSerializer()},
        tags=["Tournament"],
        operation_summary="Tournament list",
    )
    def get_tournament_list(self, request):
        tournaments = Tournament.objects.all()
        serializer = TournamentSerializer(tournaments, many=True,context={"request": request})
        return Response(serializer.data,status=status.HTTP_200_OK)

class SubscriptionViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: SubscriptionSerializer()},
        tags=["Subscription"],
    )
    def get_subscription_plan_list(self, request):
        subscription_plans = SubscriptionPlan.objects.all()
        serializer = SubscriptionSerializer(subscription_plans, many=True,context={"request": request})
        return Response(serializer.data,status=status.HTTP_200_OK)