import base64
from .serializers import MerchatTransactionsModelSerializer,PaymeTransactionSerializer
from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.viewsets import ViewSet
from drf_yasg.utils import swagger_auto_schema
from payment.utils.exceptions import MethodNotFound, PermissionDenied,IncorrectAmount
from payment.utils.logger import logged
from payment.methods.check_transaction import CheckTransaction
from payment.methods.create_transaction import CreateTransaction
from payment.methods.cancel_transaction import CancelTransaction
from payment.methods.perform_transaction import PerformTransaction
from payment.methods.check_perform_transaction import CheckPerformTransaction
from base.models import Order
class MerchantAPIView(APIView):
    permission_classes = ()
    authentication_classes = ()

    def post(self, request, *args, **kwargs):
        password = request.META.get('HTTP_AUTHORIZATION')
        if not self.authorize(password):
            return Response({
                "id": request.data.get("id"),
                "error": {"code": -32504, "message": "Permission denied"},
                "result": None
            })
        incoming_data = request.data
        incoming_method = incoming_data.get("method")
        request_id = incoming_data.get("id")

        logged(f"Payme Request: {incoming_method} - Data: {incoming_data}", "info")

        try:
            paycom_method_instance = self.get_paycom_method_by_name(incoming_method)


            response_data = paycom_method_instance(incoming_data.get("params"))

            if response_data and "error" in response_data:
                return Response({
                    "id": request_id,
                    "error": response_data["error"],
                    "result": None
                })

            return Response({
                "id": request_id,
                "result": response_data.get("result") if response_data else None,
                "error": None
            })

        except MethodNotFound:
            return Response({
                "id": request_id,
                "error": {"code": -32601, "message": "Method not found"},
                "result": None
            })
        except Exception as e:
            import traceback
            traceback.print_exc()

            logged(f"Global error in MerchantAPIView: {str(e)}", "error")
            return Response({
                "id": request_id,
                "error": {"code": -32400, "message": "Internal error"},
                "result": None
            })

    @staticmethod
    def get_paycom_method_by_name(incoming_method: str):
        available_methods = {
            "CheckTransaction": CheckTransaction,
            "CreateTransaction": CreateTransaction,
            "CancelTransaction": CancelTransaction,
            "PerformTransaction": PerformTransaction,
            "CheckPerformTransaction": CheckPerformTransaction
        }

        if incoming_method not in available_methods:
            raise MethodNotFound()

        return available_methods[incoming_method]()

    @staticmethod
    def authorize(password: str) -> bool:
        if not password or not isinstance(password, str):
            return False

        try:
            encoded_credentials = password.split()[-1]
            decoded_credentials = base64.b64decode(encoded_credentials).decode('utf-8')

            actual_key = decoded_credentials.split(':')[-1]
            return actual_key == settings.PAYME.get('PAYME_KEY')
        except Exception:
            return False

class MerchantViewSet(ViewSet):
    @swagger_auto_schema(
        responses={200: PaymeTransactionSerializer()},
        tags=['Payment'],
    )
    def check_perform(self,request):
        data = request.data
        order = Order.objects.all()
        print(data)

        if data["method"] == "CheckPerformTransaction":
            return CheckPerformTransaction()







