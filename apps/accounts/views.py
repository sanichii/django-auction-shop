import logging

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import UserLoginForm, UserRegisterForm

logger = logging.getLogger(__name__)


def register_view(request):
    if request.user.is_authenticated:
        return redirect('catalog:product_list')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logger.info('New user registered: username=%s role=%s', user.username, user.role)
            messages.success(request, 'ثبت‌نام با موفقیت انجام شد.')
            return redirect('accounts:profile')
        logger.warning('Failed registration attempt with errors: %s', form.errors.as_json())
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('catalog:product_list')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            logger.info('User logged in: username=%s', user.username)
            messages.success(request, f'خوش آمدید {user.username}!')
            return redirect('accounts:profile')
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
    return render(request, 'accounts/profile.html')