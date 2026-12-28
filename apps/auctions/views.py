import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from apps.catalog.models import Product

from .forms import BidForm

logger = logging.getLogger(__name__)


@login_required(login_url='accounts:login')
@require_POST
def place_bid(request, product_id):
    product = get_object_or_404(Product.objects.active(), pk=product_id)

    form = BidForm(request.POST)
    if not form.is_valid():
        logger.warning('Invalid bid form: product=%s user=%s', product.pk, request.user.username)
        messages.error(request, 'مبلغ وارد شده معتبر نیست.')
        return redirect('catalog:product_detail', pk=product.pk)

    bid = form.save(commit=False)
    bid.product = product
    bid.bidder = request.user

    try:
        bid.full_clean()
        bid.save()
        logger.info('Bid placed: product=%s user=%s amount=%s', product.pk, request.user.username, bid.amount)
        messages.success(request, f'پیشنهاد شما به مبلغ {bid.amount:,} تومان با موفقیت ثبت شد.')
    except ValidationError as exc:
        error_text = ' '.join(exc.messages)
        logger.warning('Bid rejected: product=%s user=%s reason=%s', product.pk, request.user.username, error_text)
        messages.error(request, error_text)

    return redirect('catalog:product_detail', pk=product.pk)