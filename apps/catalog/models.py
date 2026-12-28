from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name='نام دسته‌بندی')
    slug = models.SlugField(max_length=120, unique=True, allow_unicode=True, verbose_name='نامک')
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name='دسته والد',
    )

    class Meta:
        verbose_name = 'دسته‌بندی'
        verbose_name_plural = 'دسته‌بندی‌ها'
        ordering = ['name']

    def __str__(self):
        return self.name


class Product(models.Model):
    class SaleType(models.TextChoices):
        DIRECT = 'direct', 'فروش مستقیم'
        AUCTION = 'auction', 'مزایده'

    seller = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name='فروشنده',
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='products',
        verbose_name='دسته‌بندی',
    )
    title = models.CharField(max_length=200, verbose_name='عنوان کالا')
    description = models.TextField(verbose_name='توضیحات')
    price = models.DecimalField(
        max_digits=14,
        decimal_places=0,
        verbose_name='قیمت فروش / قیمت پایه (تومان)',
    )
    image = models.ImageField(
        upload_to='products/%Y/%m/',
        blank=True,
        null=True,
        verbose_name='تصویر کالا',
    )
    sale_type = models.CharField(
        max_length=10,
        choices=SaleType.choices,
        default=SaleType.DIRECT,
        verbose_name='نوع فروش',
    )
    auction_start = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='زمان شروع مزایده',
    )
    auction_end = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='زمان پایان مزایده',
    )
    is_active = models.BooleanField(default=True, verbose_name='فعال')
    is_sold = models.BooleanField(default=False, verbose_name='فروخته‌شده')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ ثبت')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    class Meta:
        verbose_name = 'کالا'
        verbose_name_plural = 'کالاها'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.get_sale_type_display()}"

    def clean(self):
        if self.price is not None and self.price <= 0:
            raise ValidationError({'price': 'قیمت باید بیشتر از صفر باشد.'})

        if self.sale_type == self.SaleType.AUCTION:
            if not self.auction_start or not self.auction_end:
                raise ValidationError('برای کالای مزایده‌ای، زمان شروع و پایان مزایده الزامی است.')
            if self.auction_end <= self.auction_start:
                raise ValidationError({'auction_end': 'زمان پایان باید بعد از زمان شروع باشد.'})
        else:
            if self.auction_start or self.auction_end:
                raise ValidationError('برای فروش مستقیم نباید زمان مزایده تعیین شود.')

    @property
    def is_auction_active(self):
        if self.sale_type != self.SaleType.AUCTION or not self.is_active or self.is_sold:
            return False
        now = timezone.now()
        return self.auction_start <= now <= self.auction_end

    @property
    def is_auction_ended(self):
        if self.sale_type != self.SaleType.AUCTION or not self.auction_end:
            return False
        return timezone.now() > self.auction_end

    @property
    def current_price(self):
        if self.sale_type == self.SaleType.AUCTION:
            highest_bid = self.bids.order_by('-amount').first()
            if highest_bid:
                return highest_bid.amount
        return self.price