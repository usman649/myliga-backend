from rest_framework.viewsets import ViewSet
from base.models import Championship
from base.serializers import ChampionshipSerializers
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
