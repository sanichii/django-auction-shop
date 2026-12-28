from datetime import timedelta
import random

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.auctions.models import Bid
from apps.catalog.models import Category, Product
from apps.orders.models import Order


class Command(BaseCommand):
    help = 'افزودن ۵۴ خودروی متنوع برای همه حالت‌های فروش (مستقیم، مزایده زنده، تمام‌شده و آینده)'

    def handle(self, *args, **options):
        now = timezone.now()
        random.seed(42)

        # 1. Users (sellers & buyers)
        sellers = []
        for username, email, phone in [
            ('icon_seller', 'seller@iconmotors.local', '09120000001'),
            ('royal_garage', 'royal@iconmotors.local', '09120000011'),
            ('classic_house', 'classic@iconmotors.local', '09120000012'),
        ]:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'role': User.Role.SELLER,
                    'phone': phone,
                    'is_email_verified': True,
                },
            )
            user.set_password('Test12345')
            user.save()
            sellers.append(user)

        buyers = []
        for username, email, phone in [
            ('ali_buyer', 'ali@iconmotors.local', '09120000002'),
            ('sara_buyer', 'sara@iconmotors.local', '09120000003'),
            ('reza_buyer', 'reza@iconmotors.local', '09120000004'),
            ('mina_buyer', 'mina@iconmotors.local', '09120000005'),
        ]:
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'role': User.Role.BUYER,
                    'phone': phone,
                    'is_email_verified': True,
                },
            )
            user.set_password('Test12345')
            user.save()
            buyers.append(user)

        # 2. Categories
        cat_specs = [
            ('کلاسیک کلکسیونی', 'classic'),
            ('کوپه و اسپرت', 'coupe-sport'),
            ('سوپراسپرت', 'supercar'),
            ('سدان لوکس', 'luxury-sedan'),
            ('شاسی‌بلند لوکس', 'luxury-suv'),
        ]
        categories = {}
        for name, slug in cat_specs:
            cat, _ = Category.objects.get_or_create(slug=slug, defaults={'name': name})
            categories[slug] = cat

        # 3. 54 realistic vehicles: (title, brand, model, year, km, trans, color, engine, cond, cat_slug, price_billion)
        cars = [
            # Classic (10)
            ('Ferrari 250 GT', 'Ferrari', '250 GT', 1962, 24800, 'manual', 'زرشکی کلاسیک', '3.0L V12', 'excellent', 'classic', 98),
            ('Jaguar E-Type Series 1', 'Jaguar', 'E-Type', 1966, 31200, 'manual', 'سبز مسابقه‌ای', '4.2L Inline-6', 'excellent', 'classic', 29),
            ('Porsche 356 Speedster', 'Porsche', '356 Speedster', 1958, 42000, 'manual', 'نقره‌ای', '1.6L Flat-4', 'excellent', 'classic', 34),
            ('Mercedes-Benz 300 SL Gullwing', 'Mercedes-Benz', '300 SL', 1955, 19500, 'manual', 'نقره‌ای متالیک', '3.0L Inline-6', 'excellent', 'classic', 165),
            ('Aston Martin DB5', 'Aston Martin', 'DB5', 1964, 28900, 'manual', 'خاکستری بریتانیایی', '4.0L Inline-6', 'excellent', 'classic', 112),
            ('Ford Mustang Shelby GT500', 'Ford', 'GT500', 1967, 51000, 'manual', 'آبی تیره', '7.0L V8', 'good', 'classic', 22),
            ('Chevrolet Corvette Stingray', 'Chevrolet', 'Corvette C2', 1963, 46300, 'manual', 'سفید صدفی', '5.4L V8', 'good', 'classic', 18),
            ('BMW 2002 Turbo', 'BMW', '2002 Turbo', 1974, 62400, 'manual', 'سفید', '2.0L Turbo I4', 'good', 'classic', 14),
            ('Lamborghini Miura P400', 'Lamborghini', 'Miura', 1968, 17800, 'manual', 'نارنجی کلاسیک', '3.9L V12', 'excellent', 'classic', 190),
            ('Alfa Romeo Giulia GTA', 'Alfa Romeo', 'Giulia GTA', 1965, 39200, 'manual', 'قرمز آلفا', '1.6L I4', 'excellent', 'classic', 26),

            # Coupe & Sport (12)
            ('Porsche 911 Carrera S', 'Porsche', '911 Carrera S', 2021, 18400, 'auto', 'قرمز کارمین', '3.0L Twin-Turbo Flat-6', 'excellent', 'coupe-sport', 34),
            ('Porsche 911 GT3 RS', 'Porsche', '911 GT3 RS', 2024, 2100, 'auto', 'سفید و قرمز', '4.0L Flat-6', 'new', 'coupe-sport', 68),
            ('BMW M4 Competition', 'BMW', 'M4 Competition', 2023, 11200, 'auto', 'سبز جزیره‌ای', '3.0L Twin-Turbo I6', 'excellent', 'coupe-sport', 19),
            ('BMW M2 Coupe', 'BMW', 'M2', 2024, 4300, 'manual', 'آبی زاندوورت', '3.0L Twin-Turbo I6', 'new', 'coupe-sport', 14),
            ('Mercedes-AMG GT R', 'Mercedes-Benz', 'AMG GT R', 2020, 14600, 'auto', 'سبز مات', '4.0L Twin-Turbo V8', 'excellent', 'coupe-sport', 38),
            ('Audi RS5 Coupe', 'Audi', 'RS5', 2022, 16500, 'auto', 'خاکستری ناردو', '2.9L Twin-Turbo V6', 'excellent', 'coupe-sport', 17),
            ('Chevrolet Corvette Z06', 'Chevrolet', 'Corvette Z06', 2023, 9800, 'auto', 'خاکستری تیره', '5.5L V8', 'new', 'coupe-sport', 29),
            ('Nissan GT-R Premium', 'Nissan', 'GT-R', 2020, 12000, 'auto', 'آبی متالیک', '3.8L Twin-Turbo V6', 'good', 'coupe-sport', 21),
            ('Toyota GR Supra', 'Toyota', 'Supra', 2023, 7400, 'manual', 'زرد', '3.0L Turbo I6', 'new', 'coupe-sport', 13),
            ('Lexus LC 500', 'Lexus', 'LC 500', 2022, 15200, 'auto', 'مشکی متالیک', '5.0L V8', 'excellent', 'coupe-sport', 16),
            ('Ford Mustang Dark Horse', 'Ford', 'Dark Horse', 2024, 1500, 'manual', 'آبی امبر', '5.0L V8', 'new', 'coupe-sport', 15),
            ('Aston Martin Vantage', 'Aston Martin', 'Vantage', 2023, 6200, 'auto', 'سبز زمردی', '4.0L Twin-Turbo V8', 'excellent', 'coupe-sport', 36),

            # Supercar (12)
            ('McLaren Senna', 'McLaren', 'Senna', 2020, 5200, 'auto', 'زرد مسابقه‌ای', '4.0L Twin-Turbo V8', 'excellent', 'supercar', 145),
            ('McLaren 720S', 'McLaren', '720S', 2022, 8100, 'auto', 'نارنجی پاپایا', '4.0L Twin-Turbo V8', 'excellent', 'supercar', 58),
            ('Ferrari SF90 Stradale', 'Ferrari', 'SF90 Stradale', 2024, 3200, 'auto', 'قرمز کورسا', '4.0L Hybrid V8', 'new', 'supercar', 92),
            ('Ferrari F8 Tributo', 'Ferrari', 'F8 Tributo', 2022, 9500, 'auto', 'زرد مودنا', '3.9L Twin-Turbo V8', 'excellent', 'supercar', 64),
            ('Ferrari 296 GTB', 'Ferrari', '296 GTB', 2024, 1800, 'auto', 'زرشکی متالیک', '3.0L Hybrid V6', 'new', 'supercar', 71),
            ('Lamborghini Huracan Tecnica', 'Lamborghini', 'Huracan', 2023, 4100, 'auto', 'سبز لیمویی', '5.2L V10', 'excellent', 'supercar', 59),
            ('Lamborghini Aventador SVJ', 'Lamborghini', 'Aventador SVJ', 2021, 6800, 'auto', 'سفید مات', '6.5L V12', 'excellent', 'supercar', 110),
            ('Lamborghini Revuelto', 'Lamborghini', 'Revuelto', 2025, 450, 'auto', 'نارنجی متالیک', '6.5L Hybrid V12', 'new', 'supercar', 135),
            ('Koenigsegg Jesko', 'Koenigsegg', 'Jesko', 2022, 900, 'auto', 'نارنجی کربن', '5.0L Twin-Turbo V8', 'new', 'supercar', 310),
            ('Bugatti Chiron Sport', 'Bugatti', 'Chiron Sport', 2021, 3600, 'auto', 'آبی و مشکی', '8.0L Quad-Turbo W16', 'excellent', 'supercar', 420),
            ('Audi R8 V10 Performance', 'Audi', 'R8 V10', 2023, 5900, 'auto', 'مشکی فانتوم', '5.2L V10', 'excellent', 'supercar', 37),
            ('Maserati MC20', 'Maserati', 'MC20', 2023, 4700, 'auto', 'سفید بیانکو', '3.0L Twin-Turbo V6', 'new', 'supercar', 46),

            # Luxury Sedan (10)
            ('Mercedes-Maybach S680', 'Mercedes-Benz', 'Maybach S680', 2024, 2100, 'auto', 'مشکی / نقره‌ای', '6.0L Twin-Turbo V12', 'new', 'luxury-sedan', 48),
            ('Rolls-Royce Ghost', 'Rolls-Royce', 'Ghost', 2023, 4500, 'auto', 'مشکی ابسیدین', '6.75L Twin-Turbo V12', 'excellent', 'luxury-sedan', 69),
            ('Bentley Flying Spur', 'Bentley', 'Flying Spur', 2023, 7200, 'auto', 'سفید مرواریدی', '6.0L Twin-Turbo W12', 'excellent', 'luxury-sedan', 49),
            ('Porsche Panamera Turbo E-Hybrid', 'Porsche', 'Panamera', 2024, 3800, 'auto', 'خاکستری آتشفشانی', '4.0L Hybrid V8', 'new', 'luxury-sedan', 31),
            ('BMW 760i xDrive', 'BMW', '760i', 2024, 5100, 'auto', 'خاکستری اکسید', '4.4L Twin-Turbo V8', 'new', 'luxury-sedan', 24),
            ('BMW M5 CS', 'BMW', 'M5 CS', 2022, 13400, 'auto', 'سبز مات', '4.4L Twin-Turbo V8', 'excellent', 'luxury-sedan', 28),
            ('Audi RS7 Sportback', 'Audi', 'RS7', 2023, 9600, 'auto', 'مشکی متالیک', '4.0L Twin-Turbo V8', 'excellent', 'luxury-sedan', 23),
            ('Mercedes-AMG E63 S', 'Mercedes-Benz', 'E63 S', 2022, 17800, 'auto', 'آبی گرافیت', '4.0L Twin-Turbo V8', 'good', 'luxury-sedan', 20),
            ('Maserati Quattroporte Trofeo', 'Maserati', 'Quattroporte', 2022, 14200, 'auto', 'سرمه‌ای', '3.8L Twin-Turbo V8', 'excellent', 'luxury-sedan', 22),
            ('Genesis G90', 'Genesis', 'G90', 2024, 2900, 'auto', 'نقره‌ای مات', '3.5L Twin-Turbo V6', 'new', 'luxury-sedan', 17),

            # Luxury SUV (10)
            ('Mercedes-AMG G63', 'Mercedes-Benz', 'G63', 2024, 3400, 'auto', 'مشکی مات', '4.0L Twin-Turbo V8', 'new', 'luxury-suv', 44),
            ('Lamborghini Urus Performante', 'Lamborghini', 'Urus', 2024, 2700, 'auto', 'زرد مات', '4.0L Twin-Turbo V8', 'new', 'luxury-suv', 52),
            ('Ferrari Purosangue', 'Ferrari', 'Purosangue', 2024, 1200, 'auto', 'زرشکی تیره', '6.5L V12', 'new', 'luxury-suv', 88),
            ('Porsche Cayenne Turbo GT', 'Porsche', 'Cayenne', 2023, 8900, 'auto', 'خاکستری قطبی', '4.0L Twin-Turbo V8', 'excellent', 'luxury-suv', 33),
            ('Rolls-Royce Cullinan', 'Rolls-Royce', 'Cullinan', 2023, 6100, 'auto', 'سفید یخی', '6.75L Twin-Turbo V12', 'excellent', 'luxury-suv', 78),
            ('Bentley Bentayga Speed', 'Bentley', 'Bentayga', 2022, 11800, 'auto', 'سبز تیره', '6.0L Twin-Turbo W12', 'excellent', 'luxury-suv', 42),
            ('Range Rover SV Autobiography', 'Land Rover', 'Range Rover SV', 2024, 2400, 'auto', 'برنزی', '4.4L Twin-Turbo V8', 'new', 'luxury-suv', 39),
            ('Aston Martin DBX707', 'Aston Martin', 'DBX707', 2023, 7600, 'auto', 'سبز مسابقه‌ای', '4.0L Twin-Turbo V8', 'excellent', 'luxury-suv', 41),
            ('BMW XM Label Red', 'BMW', 'XM', 2024, 1900, 'auto', 'مشکی و قرمز', '4.4L Hybrid V8', 'new', 'luxury-suv', 30),
            ('Audi RS Q8', 'Audi', 'RS Q8', 2023, 10200, 'auto', 'خاکستری دیتونا', '4.0L Twin-Turbo V8', 'excellent', 'luxury-suv', 25),
        ]

        created_count = 0
        for idx, car in enumerate(cars):
            title, brand, model_name, year, mileage, trans, color, engine, cond, cat_slug, price_b = car
            price = price_b * 1_000_000_000
            seller = sellers[idx % len(sellers)]

            # Distribution across all sale states (total 54):
            # 0..17  -> 18 Live Auctions (with bids)
            # 18..37 -> 20 Direct Sales
            # 38..47 -> 10 Ended Auctions (sold with winning order)
            # 48..53 -> 6 Upcoming Auctions
            if idx < 18:
                sale_type = Product.SaleType.AUCTION
                auction_start = now - timedelta(hours=random.randint(6, 48))
                auction_end = now + timedelta(days=random.randint(1, 6), hours=random.randint(1, 12))
                is_sold = False
                state = 'live_auction'
            elif idx < 38:
                sale_type = Product.SaleType.DIRECT
                auction_start = None
                auction_end = None
                is_sold = False
                state = 'direct'
            elif idx < 48:
                sale_type = Product.SaleType.AUCTION
                auction_start = now - timedelta(days=random.randint(6, 12))
                auction_end = now - timedelta(hours=random.randint(2, 72))
                is_sold = True
                state = 'ended_auction'
            else:
                sale_type = Product.SaleType.AUCTION
                auction_start = now + timedelta(days=random.randint(1, 4))
                auction_end = auction_start + timedelta(days=random.randint(3, 7))
                is_sold = False
                state = 'upcoming_auction'

            description = (
                f'خودروی {title} مدل {year} با رنگ {color}، گیربکس '
                f'{"اتوماتیک" if trans == "auto" else "دستی"} و پیشرانه {engine}. '
                f'کارکرد ثبت‌شده {mileage:,} کیلومتر و آماده کارشناسی و تحویل.'
            )

            product, created = Product.objects.get_or_create(
                title=title,
                defaults={
                    'seller': seller,
                    'category': categories[cat_slug],
                    'brand': brand,
                    'model_name': model_name,
                    'year': year,
                    'mileage': mileage,
                    'transmission': trans,
                    'color': color,
                    'engine': engine,
                    'condition': cond,
                    'description': description,
                    'price': price,
                    'sale_type': sale_type,
                    'auction_start': auction_start,
                    'auction_end': auction_end,
                    'is_active': True,
                    'is_sold': is_sold,
                },
            )

            if created:
                created_count += 1
                if state in ('live_auction', 'ended_auction'):
                    num_bids = random.randint(2, 5)
                    current = price
                    last_bidder = None
                    for _ in range(num_bids):
                        step = max(500_000_000, int(price * 0.03))
                        current += step
                        bidder = random.choice(buyers)
                        Bid.objects.create(product=product, bidder=bidder, amount=current)
                        last_bidder = bidder

                    if state == 'ended_auction' and last_bidder:
                        Order.objects.get_or_create(
                            product=product,
                            defaults={
                                'buyer': last_bidder,
                                'order_type': Order.OrderType.AUCTION_WIN,
                                'total_price': current,
                                'status': Order.Status.PAID,
                            },
                        )

        total = Product.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f'تمام شد! {created_count} خودروی جدید اضافه شد (مجموع کل خودروها در دیتابیس: {total})'
        ))