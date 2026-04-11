from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'order_id', 'user_id', 'amount', 'status', 'payment_method', 'created_at']
    list_filter = ['status', 'payment_method']
    readonly_fields = ['transaction_id', 'created_at', 'updated_at']
    search_fields = ['transaction_id', 'order_id']
