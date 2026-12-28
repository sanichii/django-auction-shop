from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.auctions.models import Bid
from apps.catalog.models import Category, Product

from .models import Order


class OrdersTests(TestCase):
    def setUp(self):
        now = timezone.now()
        self.seller = User.objects.create_user(
            username='seller_o', email='so@test.com', password='Pass12345', role=User.Role.SELLER
        )
        self.buyer = User.objects.create_user(
            username='buyer_o', email='bo@test.com', password='Pass12345', role=User.Role.BUYER
        )
        cat = Category.objects.create(name='سدان', slug='sedan')
        self.direct_car = Product.objects.create(
            seller=self.seller,
            category=cat,
            title='BMW M5',
            price=20000000000,
            description='Direct car',
            sale_type=Product.SaleType.DIRECT,
        )
        self.ended_car = Product.objects.create(
            seller=self.seller,
            category=cat,
            title='Audi RS7',
            price=18000000000,
            description='Ended auction',
            sale_type=Product.SaleType.AUCTION,
            auction_start=now - timedelta(days=5),
            auction_end=now - timedelta(hours=2),
        )
        Bid.objects.create(product=self.ended_car, bidder=self.buyer, amount=22000000000)

    def test_buy_direct_creates_paid_order(self):
        self.client.force_login(self.buyer)
        response = self.client.post(reverse('orders:buy_direct', kwargs={'product_id': self.direct_car.pk}))
        self.assertEqual(response.status_code, 302)

        self.direct_car.refresh_from_db()
        self.assertTrue(self.direct_car.is_sold)
        self.assertEqual(Order.objects.paid().count(), 1)

    def test_finalize_auction_selects_winner(self):
        self.client.force_login(self.seller)
        response = self.client.post(reverse('orders:finalize_auction', kwargs={'product_id': self.ended_car.pk}))
        self.assertEqual(response.status_code, 302)

        self.ended_car.refresh_from_db()
        self.assertTrue(self.ended_car.is_sold)
        self.assertEqual(Order.objects.auction_wins().count(), 1)