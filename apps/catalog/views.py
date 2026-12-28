import logging

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from apps.auctions.models import Bid

from .forms import ProductForm
from .models import Category, Product

logger = logging.getLogger(__name__)


def product_list(request):
    products = Product.objects.active().select_related('category', 'seller')
    categories = Category.objects.all()
    brands = (
        Product.objects.active()
        .exclude(brand__isnull=True)
        .exclude(brand__exact='')
        .values_list('brand', flat=True)
        .distinct()
        .order_by('brand')
    )

    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    sale_type = request.GET.get('sale_type', request.COOKIES.get('preferred_sale_type', '')).strip()
    selected_brand = request.GET.get('brand', '').strip()
    selected_transmission = request.GET.get('transmission', '').strip()
    year_min = request.GET.get('year_min', '').strip()
    year_max = request.GET.get('year_max', '').strip()

    if query:
        products = products.filter(
            Q(title__icontains=query) | Q(brand__icontains=query) | Q(model_name__icontains=query)
        )
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if sale_type in (Product.SaleType.DIRECT, Product.SaleType.AUCTION):
        products = products.filter(sale_type=sale_type)
    if selected_brand:
        products = products.filter(brand__iexact=selected_brand)
    if selected_transmission in (Product.Transmission.AUTOMATIC, Product.Transmission.MANUAL):
        products = products.filter(transmission=selected_transmission)
    if year_min.isdigit():
        products = products.filter(year__gte=int(year_min))
    if year_max.isdigit():
        products = products.filter(year__lte=int(year_max))

    featured_car = Product.objects.active_auctions().first() or products.first()
    total_count = products.count()

    paginator = Paginator(products, 8)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    query_params = request.GET.copy()
    query_params.pop('page', None)

    context = {
        'products': page_obj,
        'page_obj': page_obj,
        'total_count': total_count,
        'query_string': query_params.urlencode(),
        'categories': categories,
        'brands': brands,
        'featured_car': featured_car,
        'query': query,
        'selected_category': category_slug,
        'selected_sale_type': sale_type,
        'selected_brand': selected_brand,
        'selected_transmission': selected_transmission,
        'year_min': year_min,
        'year_max': year_max,
    }
    response = render(request, 'catalog/product_list.html', context)

    if 'sale_type' in request.GET:
        if sale_type in (Product.SaleType.DIRECT, Product.SaleType.AUCTION):
            response.set_cookie('preferred_sale_type', sale_type, max_age=60 * 60 * 24 * 7, httponly=True)
        else:
            response.delete_cookie('preferred_sale_type')

    return response


def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.active().select_related('category', 'seller'),
        pk=pk,
    )

    recent = request.session.get('recently_viewed', [])
    if pk in recent:
        recent.remove(pk)
    recent.insert(0, pk)
    request.session['recently_viewed'] = recent[:5]
    request.session.modified = True

    similar_products = Product.objects.active().filter(category=product.category).exclude(pk=product.pk)[:4]
    bids = Bid.objects.for_product(product)

    logger.info('Product viewed: id=%s title=%s user=%s', product.pk, product.title, request.user)

    context = {
        'product': product,
        'similar_products': similar_products,
        'bids': bids,
        'highest_bid': bids.first(),
    }
    return render(request, 'catalog/product_detail.html', context)


@login_required(login_url='accounts:login')
def product_create(request):
    if not request.user.is_seller:
        logger.warning('Unauthorized product_create attempt by user=%s', request.user.username)
        messages.error(request, 'فقط فروشندگان مجاز به ثبت خودرو هستند.')
        return redirect('catalog:product_list')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        form.instance.seller = request.user
        if form.is_valid():
            product = form.save()
            logger.info('Product created: id=%s title=%s seller=%s', product.pk, product.title, request.user.username)
            messages.success(request, f'خودروی «{product.title}» با موفقیت ثبت شد.')
            return redirect('catalog:product_detail', pk=product.pk)
    else:
        form = ProductForm()

    return render(request, 'catalog/product_form.html', {'form': form})


@login_required(login_url='accounts:login')
def my_products(request):
    if not request.user.is_seller:
        messages.error(request, 'این بخش فقط برای فروشندگان است.')
        return redirect('catalog:product_list')

    products = Product.objects.filter(seller=request.user).select_related('category').prefetch_related('bids')
    return render(request, 'catalog/my_products.html', {'products': products})