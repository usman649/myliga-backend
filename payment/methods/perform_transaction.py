import time
from django.db import transaction as db_transaction
from payment.models import MerchatTransactionsModel
from base.models import UserSubscription, TournamentParticipant, Order


class PerformTransaction:
    def __call__(self, params: dict) -> dict:
        _id = params.get('id')

        try:
            with db_transaction.atomic():
                # Tranzaksiyani bazada bloklab olamiz (poyga holatining oldini olish uchun)
                transaction = MerchatTransactionsModel.objects.select_for_update().get(_id=_id)

                # Agar tranzaksiya hali bajarilmagan bo'lsa (state == 1)
                if transaction.state == 1:
                    # 1. Buyurtmani (Order) topamiz
                    try:
                        order = Order.objects.get(id=transaction.order_id)
                    except Order.DoesNotExist:
                        return {"error": {"code": -31050, "message": "Order not found"}}

                    # 2. Buyurtma turiga qarab mantiqni bajaramiz
                    self._process_order_logic(order)

                    # 3. Tranzaksiya holatini yangilaymiz
                    transaction.state = 2
                    transaction.perform_time = int(time.time() * 1000)
                    transaction.save()

                # Agar tranzaksiya allaqachon bajarilgan bo'lsa, shunchaki natijani qaytaramiz
                return {
                    "result": {
                        "perform_time": int(transaction.perform_time),
                        "transaction": str(transaction.transaction_id),
                        "state": int(transaction.state)
                    }
                }

        except MerchatTransactionsModel.DoesNotExist:
            return {"error": {"code": -31003, "message": "Transaction not found"}}
        except Exception as e:
            # Xatolikni terminalda ko'rish uchun
            print(f"PerformTransaction Error: {str(e)}")
            return {"error": {"code": -31008, "message": str(e)}}

    def _process_order_logic(self, order):
        if order.order_type == 'subscription':
            UserSubscription.objects.create(
                user=order.user,
                plan=order.plan,
                is_active=True
            )

        elif order.order_type == 'tournament':
            TournamentParticipant.objects.create(
                user=order.user,
                tournament=order.tournament
            )

        order.status = 'paid'
        order.save()