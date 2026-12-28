from django.contrib import admin

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'parent')
    list_filter = ('parent',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'seller', 'category', 'sale_type', 'price', 'is_active', 'is_sold', 'created_at')
    list_filter = ('sale_type', 'is_active', 'is_sold', 'category')
    search_fields = ('title', 'description', 'seller__username')
    list_editable = ('is_active',)