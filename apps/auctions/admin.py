from django.contrib import admin

from .models import Bid


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ('product', 'bidder', 'amount', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('product__title', 'bidder__username')
    readonly_fields = ('created_at',)