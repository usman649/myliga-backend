from django.contrib import admin
from .models import MerchatTransactionsModel

@admin.register(MerchatTransactionsModel)
class MerchatTransactionsAdmin(admin.ModelAdmin):
    list_display = (
        'transaction_id',
        'order_id',
        'amount',

    )
    list_filter = (
        'created_at',
    )
