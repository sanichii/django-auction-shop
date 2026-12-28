from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.catalog.models import Product

from .models import Order


@login_required(login_url='accounts:login')
@require_POST
def buy_direct(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    if product.sale_type != Product.SaleType.DIRECT:
        messages.error(request, 'این خودرو به صورت فروش مستقیم عرضه نشده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    if product.is_sold:
        messages.error(request, 'این خودرو قبلاً فروخته شده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    if product.seller_id == request.user.id:
        messages.error(request, 'شما نمی‌توانید خودروی خودتان را خریداری کنید.')
        return redirect('catalog:product_detail', pk=product.pk)

    with transaction.atomic():
        product.is_sold = True
        product.save(update_fields=['is_sold'])
        Order.objects.create(
            buyer=request.user,
            product=product,
            order_type=Order.OrderType.DIRECT,
            total_price=product.price,
            status=Order.Status.PAID,
        )

    messages.success(request, f'خرید خودروی «{product.title}» با موفقیت انجام شد!')
    return redirect('orders:my_orders')


@login_required(login_url='accounts:login')
@require_POST
def finalize_auction(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    if product.sale_type != Product.SaleType.AUCTION or not product.is_auction_ended:
        messages.error(request, 'این مزایده هنوز به پایان نرسیده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    if product.is_sold:
        messages.info(request, 'نتیجه این مزایده قبلاً نهایی شده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    highest_bid = product.bids.select_related('bidder').order_by('-amount', '-created_at').first()
    if not highest_bid:
        messages.warning(request, 'هیچ پیشنهادی برای این مزایده ثبت نشده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    with transaction.atomic():
        product.is_sold = True
        product.save(update_fields=['is_sold'])
        Order.objects.create(
            buyer=highest_bid.bidder,
            product=product,
            order_type=Order.OrderType.AUCTION_WIN,
            total_price=highest_bid.amount,
            status=Order.Status.PENDING,
        )

    messages.success(
        request,
        f'مزایده نهایی شد! برنده: {highest_bid.bidder.username} با مبلغ {highest_bid.amount:,} تومان.',
    )
    return redirect('catalog:product_detail', pk=product.pk)


@login_required(login_url='accounts:login')
def my_orders(request):
    orders = Order.objects.filter(buyer=request.user).select_related('product', 'product__seller')
    return render(request, 'orders/my_orders.html', {'orders': orders})