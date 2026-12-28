import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.auctions.models import Bid
from apps.catalog.models import Product

from .models import Order

logger = logging.getLogger(__name__)


@login_required(login_url='accounts:login')
@require_POST
def buy_direct(request, product_id):
    product = get_object_or_404(Product.objects.active(), pk=product_id)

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
        order = Order.objects.create(
            buyer=request.user,
            product=product,
            order_type=Order.OrderType.DIRECT,
            total_price=product.price,
            status=Order.Status.PAID,
        )

    logger.info('Direct order created: order=%s product=%s buyer=%s price=%s', order.id, product.pk, request.user.username, order.total_price)
    messages.success(request, f'خرید خودروی «{product.title}» با موفقیت انجام شد!')
    return redirect('orders:my_orders')


@login_required(login_url='accounts:login')
@require_POST
def finalize_auction(request, product_id):
    product = get_object_or_404(Product.objects.active(), pk=product_id)

    if product.sale_type != Product.SaleType.AUCTION or not product.is_auction_ended:
        messages.error(request, 'این مزایده هنوز به پایان نرسیده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    if product.is_sold:
        messages.info(request, 'نتیجه این مزایده قبلاً نهایی شده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    highest_bid = Bid.objects.highest_for_product(product)
    if not highest_bid:
        messages.warning(request, 'هیچ پیشنهادی برای این مزایده ثبت نشده است.')
        return redirect('catalog:product_detail', pk=product.pk)

    with transaction.atomic():
        product.is_sold = True
        product.save(update_fields=['is_sold'])
        order = Order.objects.create(
            buyer=highest_bid.bidder,
            product=product,
            order_type=Order.OrderType.AUCTION_WIN,
            total_price=highest_bid.amount,
            status=Order.Status.PENDING,
        )

    logger.info('Auction finalized: order=%s product=%s winner=%s amount=%s', order.id, product.pk, highest_bid.bidder.username, highest_bid.amount)
    messages.success(
        request,
        f'مزایده نهایی شد! برنده: {highest_bid.bidder.username} با مبلغ {highest_bid.amount:,} تومان.',
    )
    return redirect('catalog:product_detail', pk=product.pk)


@login_required(login_url='accounts:login')
def my_orders(request):
    orders = Order.objects.for_buyer(request.user)
    return render(request, 'orders/my_orders.html', {'orders': orders})