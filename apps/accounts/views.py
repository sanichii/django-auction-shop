import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode

from apps.auctions.models import Bid
from apps.catalog.models import Product
from apps.orders.models import Order

from .forms import UserLoginForm, UserRegisterForm
from .models import User

logger = logging.getLogger(__name__)


def _send_verification_email(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    verify_url = request.build_absolute_uri(
        reverse('accounts:verify_email', kwargs={'uidb64': uid, 'token': token})
    )
    send_mail(
        subject='تایید حساب کاربری در آیکون موتورز',
        message=f'سلام {user.username}،\nبرای تایید ایمیل خود روی لینک زیر کلیک کنید:\n{verify_url}',
        from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@iconmotors.local'),
        recipient_list=[user.email],
        fail_silently=False,
    )
    logger.info('Verification email sent to user=%s email=%s', user.username, user.email)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            _send_verification_email(request, user)
            logger.info('New user registered: username=%s role=%s', user.username, user.role)
            messages.success(request, 'ثبت‌نام انجام شد! لینک تایید ایمیل ارسال گردید (در کنسول سرور قابل مشاهده است).')
            return redirect('accounts:dashboard')
        logger.warning('Failed registration attempt: %s', form.errors.as_json())
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def verify_email_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_email_verified = True
        user.save(update_fields=['is_email_verified'])
        logger.info('Email verified for user=%s', user.username)
        messages.success(request, 'ایمیل شما با موفقیت تایید شد!')
    else:
        logger.warning('Invalid email verification link used.')
        messages.error(request, 'لینک تایید نامعتبر یا منقضی شده است.')

    return redirect('accounts:dashboard')


@login_required(login_url='accounts:login')
def resend_verification_view(request):
    if request.user.is_email_verified:
        messages.info(request, 'ایمیل شما قبلاً تایید شده است.')
    else:
        _send_verification_email(request, request.user)
        messages.success(request, 'لینک تایید مجدد ارسال شد (ترمینال سرور را بررسی کنید).')
    return redirect('accounts:dashboard')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            logger.info('User logged in: username=%s', user.username)
            messages.success(request, f'خوش آمدید {user.username}!')
            return redirect('accounts:dashboard')
        logger.warning('Failed login attempt for username=%s', request.POST.get('username'))
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    if request.user.is_authenticated:
        logger.info('User logged out: username=%s', request.user.username)
    logout(request)
    messages.info(request, 'از حساب کاربری خود خارج شدید.')
    return redirect('accounts:login')


@login_required(login_url='accounts:login')
def profile_view(request):
    return redirect('accounts:dashboard')


@login_required(login_url='accounts:login')
def dashboard_view(request):
    user = request.user
    context = {'user': user}

    if user.is_seller:
        my_products = Product.objects.filter(seller=user).prefetch_related('bids')
        context.update({
            'my_products': my_products,
            'total_products': my_products.count(),
            'active_auctions_count': my_products.filter(sale_type=Product.SaleType.AUCTION, is_sold=False).count(),
            'sold_count': my_products.filter(is_sold=True).count(),
            'received_bids': Bid.objects.filter(product__seller=user).select_related('product', 'bidder')[:10],
        })
    else:
        my_bids = Bid.objects.for_user(user)[:10]
        my_orders = Order.objects.for_buyer(user)
        recent_ids = request.session.get('recently_viewed', [])
        context.update({
            'my_bids': my_bids,
            'my_orders': my_orders,
            'total_bids': Bid.objects.filter(bidder=user).count(),
            'total_orders': my_orders.count(),
            'recently_viewed': Product.objects.active().filter(pk__in=recent_ids),
        })

    return render(request, 'accounts/dashboard.html', context)