from datetime import timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User

from .models import Category, Product


class CatalogTests(TestCase):
    def setUp(self):
        now = timezone.now()
        self.seller = User.objects.create_user(
            username='seller_test',
            email='seller@test.com',
            password='StrongPassword123',
            role=User.Role.SELLER,
        )
        self.category = Category.objects.create(name='کلاسیک', slug='classic')
        self.direct_car = Product.objects.create(
            seller=self.seller,
            category=self.category,
            title='Jaguar E-Type',
            brand='Jaguar',
            year=1966,
            price=25000000000,
            description='Classic car',
            sale_type=Product.SaleType.DIRECT,
        )
        self.auction_car = Product.objects.create(
            seller=self.seller,
            category=self.category,
            title='Ferrari 250 GT',
            brand='Ferrari',
            year=1962,
            price=95000000000,
            description='Auction car',
            sale_type=Product.SaleType.AUCTION,
            auction_start=now - timedelta(hours=2),
            auction_end=now + timedelta(days=2),
        )

    def test_product_managers(self):
        self.assertEqual(Product.objects.direct_sales().count(), 1)
        self.assertEqual(Product.objects.active_auctions().count(), 1)

    def test_product_list_view(self):
        response = self.client.get(reverse('catalog:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jaguar E-Type')
        self.assertContains(response, 'Ferrari 250 GT')

    def test_auction_requires_valid_dates(self):
        invalid = Product(
            seller=self.seller,
            category=self.category,
            title='Bad Auction',
            price=1000,
            description='Missing dates',
            sale_type=Product.SaleType.AUCTION,
        )
        with self.assertRaises(ValidationError):
            invalid.full_clean()

    def test_detail_tracks_session_recently_viewed(self):
        self.client.get(reverse('catalog:product_detail', kwargs={'pk': self.direct_car.pk}))
        self.assertIn(self.direct_car.pk, self.client.session.get('recently_viewed', []))