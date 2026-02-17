from decimal import Decimal
from django.db import transaction as db_transaction
from django.db.models import F

def distribute_order_funds(payme_transaction, action='income'):

    total_amount = Decimal(str(payme_transaction.amount)) / 100

    if action == 'refund':
        total_amount = -total_amount

    u1_share = (total_amount * Decimal('0.45')).quantize(Decimal('0.01'))
    u2_share = (total_amount * Decimal('0.45')).quantize(Decimal('0.01'))
    admin_share = total_amount - (u1_share + u2_share)

    distribution = [
        ('user1', u1_share),
        ('user2', u2_share),
        ('admin', admin_share),
    ]

    with db_transaction.atomic():
        for box_name, share in distribution:
            box, created = Cashbox.objects.get_or_create(name=box_name)
            Cashbox.objects.filter(id=box.id).update(balance=F('balance') + share)

            CashboxHistory.objects.create(
                cashbox=box,
                order_id=payme_transaction.order_id,
                amount=share,
                transaction_id=payme_transaction._id,
                action_type=action
            )