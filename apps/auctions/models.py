from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.catalog.models import Product


class BidManager(models.Manager):
    def for_product(self, product):
        return self.get_queryset().filter(product=product).select_related('bidder').order_by('-amount', '-created_at')

    def highest_for_product(self, product):
        return self.for_product(product).first()

    def for_user(self, user):
        return self.get_queryset().filter(bidder=user).select_related('product').order_by('-created_at')


class Bid(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='bids',
        verbose_name='کالا',
    )
    bidder = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bids',
        verbose_name='پیشنهاددهنده',
    )
    amount = models.DecimalField(
        max_digits=14,
        decimal_places=0,
        verbose_name='مبلغ پیشنهادی (تومان)',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='زمان ثبت پیشنهاد')

    objects = BidManager()

    class Meta:
        verbose_name = 'پیشنهاد قیمت'
        verbose_name_plural = 'پیشنهادهای قیمت'
        ordering = ['-amount', '-created_at']

    def __str__(self):
        return f"{self.bidder.username} - {self.product.title} ({self.amount:,})"

    def clean(self):
        if not self.product_id or not self.bidder_id:
            return

        if self.product.sale_type != Product.SaleType.AUCTION:
            raise ValidationError('ثبت پیشنهاد قیمت فقط برای کالاهای مزایده‌ای مجاز است.')

        if not self.product.is_auction_active:
            raise ValidationError('این مزایده در حال حاضر فعال نیست.')

        if self.bidder_id == self.product.seller_id:
            raise ValidationError('فروشنده نمی‌تواند روی کالای خودش پیشنهاد ثبت کند.')

        highest_bid = self.product.bids.exclude(pk=self.pk).order_by('-amount').first()
        if highest_bid and self.amount <= highest_bid.amount:
            raise ValidationError(
                f'مبلغ پیشنهادی باید بیشتر از بالاترین پیشنهاد فعلی ({highest_bid.amount:,} تومان) باشد.'
            )
        if not highest_bid and self.amount < self.product.price:
            raise ValidationError(
                f'مبلغ پیشنهادی نباید کمتر از قیمت پایه ({self.product.price:,} تومان) باشد.'
            )