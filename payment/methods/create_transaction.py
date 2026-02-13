import uuid
import time
from payment.models import MerchatTransactionsModel


class CreateTransaction:
    def __call__(self, params: dict) -> dict:
        _id = params.get('id')
        order_id = params.get('account', {}).get('order_id')
        amount = params.get('amount')

        try:
            transaction = MerchatTransactionsModel.objects.filter(
                order_id=order_id
            ).last()

            if transaction is not None:
                if transaction._id != _id:
                    return {
                        "error": {
                            "code": -31050,
                            "message": "Order already has an active transaction"
                        }
                    }

                return {
                    "result": {
                        "create_time": int(transaction.created_at_ms),
                        "transaction": str(transaction.transaction_id),
                        "state": int(transaction.state),
                    }
                }

            new_transaction = MerchatTransactionsModel.objects.create(
                _id=_id,
                order_id=order_id,
                transaction_id=str(uuid.uuid4()),
                amount=float(amount),
                created_at_ms=int(time.time() * 1000),
                state=1
            )

            return {
                "result": {
                    "create_time": int(new_transaction.created_at_ms),
                    "transaction": str(new_transaction.transaction_id),
                    "state": int(new_transaction.state),
                }
            }

        except Exception as e:
            print(f"DEBUG ERROR: {str(e)}")
            return {
                "error": {
                    "code": -31008,
                    "message": f"Internal error: {str(e)}"
                }
            }