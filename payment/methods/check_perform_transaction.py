from base.models import Order


class CheckPerformTransaction:
    def __call__(self, params: dict) -> dict:
        order_id = params.get('account', {}).get('order_id')
        amount = params.get('amount')

        try:
            order = Order.objects.get(id=order_id)
            if int(order.amount * 100) != int(amount):
                return {"error": {"code": -31001, "message": "Incorrect amount"}}

            return {"result": {"allow": True}}
        except Order.DoesNotExist:
            return {"error": {"code": -31050, "message": "Order not found"}}