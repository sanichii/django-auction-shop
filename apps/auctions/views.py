from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

from apps.catalog.models import Product

from .forms import BidForm


@login_required(login_url='accounts:login')
@require_POST
def place_bid(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    form = BidForm(request.POST)
    if not form.is_valid():
        messages.error(request, 'مبلغ وارد شده معتبر نیست.')
        return redirect('catalog:product_detail', pk=product.pk)

    bid = form.save(commit=False)
    bid.product = product
    bid.bidder = request.user

    try:
        bid.full_clean()
        bid.save()
        messages.success(request, f'پیشنهاد شما به مبلغ {bid.amount:,} تومان با موفقیت ثبت شد.')
    except ValidationError as exc:
        error_text = ' '.join(exc.messages)
        messages.error(request, error_text)

    return redirect('catalog:product_detail', pk=product.pk)