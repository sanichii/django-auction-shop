from django.conf import settings
from django.db import models

from apps.catalog.models import Product


class OrderManager(models.Manager):
    def for_buyer(self, user):
        return self.get_queryset().filter(buyer=user).select_related('product', 'product__seller')

    def paid(self):
        return self.get_queryset().filter(status=Order.Status.PAID)

    def pending(self):
        return self.get_queryset().filter(status=Order.Status.PENDING)

    def direct(self):
        return self.get_queryset().filter(order_type=Order.OrderType.DIRECT)

    def auction_wins(self):
        return self.get_queryset().filter(order_type=Order.OrderType.AUCTION_WIN)


class Order(models.Model):
    class OrderType(models.TextChoices):
        DIRECT = 'direct', 'خرید مستقیم'
        AUCTION_WIN = 'auction_win', 'برنده مزایده'

    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار پرداخت'
        PAID = 'paid', 'پرداخت‌شده'
        CANCELLED = 'cancelled', 'لغوشده'

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name='خریدار',
    )
    product = models.OneToOneField(
        Product,
        on_delete=models.PROTECT,
        related_name='order',
        verbose_name='کالا',
    )
    order_type = models.CharField(
        max_length=15,
        choices=OrderType.choices,
        default=OrderType.DIRECT,
        verbose_name='نوع سفارش',
    )
    total_price = models.DecimalField(
        max_digits=14,
        decimal_places=0,
        verbose_name='مبلغ کل (تومان)',
    )
    status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name='وضعیت سفارش',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت سفارش')

    objects = OrderManager()

    class Meta:
        verbose_name = 'سفارش'
        verbose_name_plural = 'سفارش‌ها'
        ordering = ['-created_at']

    def __str__(self):
        return f"سفارش #{self.id} - {self.product.title} ({self.buyer.username})"