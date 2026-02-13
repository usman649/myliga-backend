from django.conf import settings
from rest_framework import serializers

from base.models import SubscriptionPlan
from .models import MerchatTransactionsModel
from payment.utils.exceptions import IncorrectAmount
from payment.utils.exceptions import PerformTransactionDoesNotExist
from base.models import Championship

class MerchatTransactionsModelSerializer(serializers.ModelSerializer):

    class Meta:
        model: MerchatTransactionsModel = MerchatTransactionsModel
        fields: str = "__all__"

    def validate(self, data):
        """
        Validate the data given to the MerchatTransactionsModel.
        """

        order_id = data.get("order_id")
        amount = data.get("amount")

        if order_id is not None:
            try:
                obj = SubscriptionPlan.objects.get(id=order_id)
                obj_price_tiyin = int(obj.price * 100)

                if obj_price_tiyin != int(amount):
                    raise IncorrectAmount()

            except SubscriptionPlan.DoesNotExist:
                raise PerformTransactionDoesNotExist()
        return data

    def validate_amount(self, amount) -> int:
        """
        Validator for Transactions Amount
        """
        if amount is not None:
            if int(amount) <= settings.PAYME.get("PAYME_MIN_AMOUNT"):
                raise IncorrectAmount()

        return amount

    def validate_order_id(self, order_id) -> int:
        """
        Use this method to check if a transaction is allowed to be executed.
        :param order_id: string -> Order Indentation.
        """
        try:
            SubscriptionPlan.objects.get(
                id=order_id,
            )
        except SubscriptionPlan.DoesNotExist:
            raise PerformTransactionDoesNotExist()

        return order_id

class PaymeTransactionSerializer(serializers.ModelSerializer):
    account = serializers.SerializerMethodField()
    reason = serializers.SerializerMethodField()
    create_time = serializers.SerializerMethodField()

    class Meta:
        model = MerchatTransactionsModel
        fields = [
            "transaction_id",
            "account",
            "amount",
            "time",
            "perform_time",
            "cancel_time",
            "state",
            "reason",
            "create_time"
        ]

    def get_account(self, obj):
        return {
            "order_id": obj.order_id
        }

    def get_reason(self, obj):
        try:
            return int(obj.reason) if obj.reason else None
        except ValueError:
            return None

    def get_create_time(self, obj):
        try:
            return int(obj.created_at_ms)
        except (TypeError, ValueError):
            return None