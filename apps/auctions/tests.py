from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.catalog.models import Category, Product

from .models import Bid


class AuctionsTests(TestCase):
    def setUp(self):
        now = timezone.now()
        self.seller = User.objects.create_user(
            username='s1', email='s1@test.com', password='Pass12345', role=User.Role.SELLER
        )
        self.buyer = User.objects.create_user(
            username='b1', email='b1@test.com', password='Pass12345', role=User.Role.BUYER
        )
        cat = Category.objects.create(name='اسپرت', slug='sport')
        self.car = Product.objects.create(
            seller=self.seller,
            category=cat,
            title='Porsche 911',
            price=10000000000,
            description='Sport coupe',
            sale_type=Product.SaleType.AUCTION,
            auction_start=now - timedelta(hours=1),
            auction_end=now + timedelta(days=1),
        )

    def test_valid_bid_and_manager(self):
        bid = Bid(product=self.car, bidder=self.buyer, amount=11000000000)
        bid.full_clean()
        bid.save()
        self.assertEqual(Bid.objects.highest_for_product(self.car), bid)

    def test_lower_bid_rejected(self):
        Bid.objects.create(product=self.car, bidder=self.buyer, amount=12000000000)
        low_bid = Bid(product=self.car, bidder=self.buyer, amount=11500000000)
        with self.assertRaises(ValidationError):
            low_bid.full_clean()

    def test_place_bid_view(self):
        self.client.force_login(self.buyer)
        response = self.client.post(
            reverse('auctions:place_bid', kwargs={'product_id': self.car.pk}),
            {'amount': 11000000000},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.car.bids.count(), 1)