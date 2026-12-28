from django.urls import path

from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('product/create/', views.product_create, name='product_create'),
    path('product/my/', views.my_products, name='my_products'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
]