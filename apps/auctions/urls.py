from django.urls import path

from . import views

app_name = 'auctions'

urlpatterns = [
    path('bid/<int:product_id>/', views.place_bid, name='place_bid'),
]