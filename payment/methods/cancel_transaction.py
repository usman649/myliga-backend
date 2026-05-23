import time
from django.db import transaction as db_transaction
from payment.models import MerchatTransactionsModel
from base.models import UserSubscription, TournamentParticipant, Order


class CancelTransaction:
    def __call__(self, params: dict) -> dict:
        _id = params.get('id')
        reason = params.get('reason')

        try:
            with db_transaction.atomic():
                # Tranzaksiyani bazada bloklab olamiz
                transaction = MerchatTransactionsModel.objects.select_for_update().get(_id=_id)

                # 1. Agar tranzaksiya allaqachon bajarilgan bo'lsa (state == 2)
                if transaction.state == 2:
                    self._cancel_order_benefits(transaction)
                    transaction.state = -2  # Pul qaytarildi (Refund)

                # 2. Agar tranzaksiya hali kutilayotgan bo'lsa (state == 1)
                elif transaction.state == 1:
                    transaction.state = -1  # Shunchaki bekor qilindi

                # 3. Agar tranzaksiya allaqachon bekor qilingan bo'lsa, status o'zgarmaydi
                # Faqat vaqt va sababni yangilaymiz (agar hali yozilmagan bo'lsa)
                if transaction.cancel_time == 0:
                    transaction.cancel_time = int(time.time() * 1000)

                transaction.reason = reason
                transaction.save()

                # Buyurtma statusini ham 'canceled' ga o'zgartiramiz
                Order.objects.filter(id=transaction.order_id).update(status='canceled')

                return {
                    "result": {
                        "state": int(transaction.state),
                        "cancel_time": int(transaction.cancel_time),
                        "transaction": str(transaction.transaction_id)
                    }
                }

        except MerchatTransactionsModel.DoesNotExist:
            return {"error": {"code": -31003, "message": "Transaction not found"}}
        except Exception as e:
            print(f"CancelTransaction Error: {str(e)}")
            return {"error": {"code": -31008, "message": str(e)}}

    def _cancel_order_benefits(self, transaction):
        """
        To'lov bekor qilinganda berilgan imtiyozlarni (obuna yoki turnir) qaytarib olish
        """
        try:
            order = Order.objects.get(id=transaction.order_id)

            if order.order_type == 'subscription':
                # Obunani o'chirib qo'yamiz
                UserSubscription.objects.filter(
                    user=order.user,
                    plan=order.plan,
                    is_active=True
                ).update(is_active=False)

            elif order.order_type == 'tournament':
                # Turnir ishtirokchilari ro'yxatidan o'chiramiz
                TournamentParticipant.objects.filter(
                    user=order.user,
                    tournament=order.tournament
                ).delete()

        except Order.DoesNotExist:
            pass  # Buyurtma topilmasa, hech narsa qilmaymiz