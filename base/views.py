from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ViewSet
from base.models import Championship, SubscriptionPlan, Tournament, Order
from base.serializers import ChampionshipSerializers, OrderCreateSerializer
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response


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
