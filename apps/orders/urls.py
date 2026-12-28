from django.urls import path

from . import views

app_name = 'orders'

urlpatterns = [
    path('my/', views.my_orders, name='my_orders'),
    path('buy/<int:product_id>/', views.buy_direct, name='buy_direct'),
    path('finalize/<int:product_id>/', views.finalize_auction, name='finalize_auction'),
]