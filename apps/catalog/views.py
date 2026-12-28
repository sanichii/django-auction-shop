from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ProductForm
from .models import Category, Product


def product_list(request):
    products = Product.objects.filter(is_active=True).select_related('category', 'seller')
    categories = Category.objects.all()

    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    sale_type = request.GET.get('sale_type', '').strip()

    if query:
        products = products.filter(title__icontains=query)
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if sale_type in (Product.SaleType.DIRECT, Product.SaleType.AUCTION):
        products = products.filter(sale_type=sale_type)

    context = {
        'products': products,
        'categories': categories,
        'query': query,
        'selected_category': category_slug,
        'selected_sale_type': sale_type,
    }
    return render(request, 'catalog/product_list.html', context)


def product_detail(request, pk):
    product = get_object_or_404(
        Product.objects.select_related('category', 'seller'),
        pk=pk,
        is_active=True,
    )
    similar_products = Product.objects.filter(
        category=product.category,
        is_active=True,
    ).exclude(pk=product.pk)[:4]

    bids = product.bids.select_related('bidder').order_by('-amount', '-created_at')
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
        messages.error(request, 'فقط فروشندگان مجاز به ثبت کالا هستند.')
        return redirect('catalog:product_list')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        form.instance.seller = request.user
        if form.is_valid():
            product = form.save()
            messages.success(request, f'کالای «{product.title}» با موفقیت ثبت شد.')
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