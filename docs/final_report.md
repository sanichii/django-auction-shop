# گزارش نهایی پروژه برنامه‌نویسی وب (Django)
## موضوع: وب‌سایت فروش و مزایده تخصصی خودرو (آیکون موتورز)

---

## ۱. نمودار فرآیندهای وب‌سایت (Process Diagram)

```mermaid
flowchart TD
    A["Guest User"] <-- B["Register or Login (accounts)"]
    B <-- C{"User Role"}

    C <--|"Seller"| D["Seller Dashboard"]
    D <-- E["Create Vehicle (catalog)"]
    E <-- F{"Sale Type"}
    F <--|"Direct Sale"| G["Publish Direct Sale Vehicle"]
    F <--|"Auction"| H["Set Auction Start and End Time"]
    D <-- I["View My Vehicles and Received Bids"]

    C <--|"Buyer"| J["Browse and Filter Vehicles (catalog)"]
    J <-- K["View Vehicle Details"]
    K <-- L{"Sale Type"}
    L <--|"Direct Sale"| M["Create Direct Order (orders)"]
    L <--|"Active Auction"| N["Place Bid (auctions)"]
    N <-- O{"Auction Ended?"}
    O <--|"Yes"| P["Select Winner and Create Order (orders)"]
    P <-- Q["View Auction Result"]
```

---

## ۲. توضیح فرآیندهای وب‌سایت به تفکیک وب‌اپلیکیشن

### ۲.۱. اپلیکیشن `accounts`
مدیریت کامل چرخه حساب کاربری شامل ثبت‌نام (با انتخاب نقش خریدار یا فروشنده)، ورود، خروج، ارسال و اعتبارسنجی توکن تایید ایمیل و نمایش داشبورد اختصاصی برای هر نقش کاربری.

### ۲.۲. اپلیکیشن `catalog`
مدیریت دسته‌بندی‌ها و خودروها، ثبت خودرو توسط فروشنده همراه با مشخصات فنی (برند، مدل، سال، کارکرد، گیربکس، رنگ، موتور، وضعیت بدنه و تصویر)، جستجو و فیلتر پیشرفته، صفحه‌بندی (Pagination)، نمایش خودروهای مشابه و مدیریت Session/Cookie برای یادآوری خودروهای دیده‌شده و فیلتر محبوب کاربر.

### ۲.۳. اپلیکیشن `auctions`
ثبت پیشنهاد قیمت برای خودروهای مزایده‌ای فعال، اعتبارسنجی قوانین مزایده (ممنوعیت پیشنهاد فروشنده روی خودروی خودش، لزوم فعال بودن بازه زمانی و بالاتر بودن پیشنهاد از قیمت پایه و بالاترین پیشنهاد قبلی) و نمایش تاریخچه پیشنهادها.

### ۲.۴. اپلیکیشن `orders`
ایجاد سفارش خرید مستقیم، نهایی‌سازی مزایده‌های پایان‌یافته و ثبت سفارش به نام بالاترین پیشنهاددهنده به صورت تراکنش اتمیک (`transaction.atomic`) و نمایش تاریخچه سفارش‌های کاربر.

---

## ۳. توضیح مدل‌ها و روابط بین آن‌ها

| اپلیکیشن | مدل | توضیح و فیلدهای کلیدی | روابط |
| :--- | :--- | :--- | :--- |
| `accounts` | `User` | ارث‌بری از `AbstractUser` شامل `role`، `email`، `phone`، `is_email_verified`، `is_phone_verified` | مدل پایه کاربر (`AUTH_USER_MODEL`) |
| `catalog` | `Category` | کلاس خودروها (`name`، `slug`، `parent`) | خودارجاع (`ForeignKey` اختیاری) |
| `catalog` | `Product` | اطلاعات کامل خودرو، قیمت، تصویر، نوع فروش (`direct`/`auction`) و بازه زمانی مزایده | `seller` ← `User`، `category` ← `Category` |
| `auctions` | `Bid` | پیشنهاد قیمت (`amount`، `created_at`) با متد `clean()` برای اعتبارسنجی | `product` ← `Product`، `bidder` ← `User` |
| `orders` | `Order` | سفارش خرید مستقیم یا برنده مزایده (`order_type`، `total_price`، `status`) | `buyer` ← `User`، `product` ← `Product` (`OneToOneField`) |

---

## ۴. معرفی Managerها و دلیل تعریف آن‌ها

1. **`ProductManager` (در `apps/catalog/models.py`):**
   - متدها: `active()`، `available()`، `direct_sales()`، `active_auctions()`، `ended_auctions()`، `upcoming_auctions()`
   - دلیل تعریف: جلوگیری از تکرار کوئری‌های فیلتر زمانی و وضعیت در Viewها و خواناتر شدن منطق نمایش مزایده‌های زنده، آینده و پایان‌یافته.

2. **`BidManager` (در `apps/auctions/models.py`):**
   - متدها: `for_product(product)`، `highest_for_product(product)`، `for_user(user)`
   - دلیل تعریف: دسترسی سریع و بهینه (با `select_related`) به تاریخچه و بالاترین پیشنهاد هر مزایده و تاریخچه پیشنهادهای هر کاربر.

3. **`OrderManager` (در `apps/orders/models.py`):**
   - متدها: `for_buyer(user)`، `paid()`، `pending()`، `direct()`، `auction_wins()`
   - دلیل تعریف: تفکیک تمیز سفارش‌های مستقیم، برندگان مزایده و وضعیت پرداخت در داشبوردها و تست‌ها.

---

## ۵. معرفی Viewهای تعریف‌شده

| اپلیکیشن | نام View | آدرس (URL) | وظیفه |
| :--- | :--- | :--- | :--- |
| `accounts` | `register_view` | `/accounts/register/` | ثبت‌نام کاربر و ارسال لینک تایید ایمیل |
| `accounts` | `login_view` | `/accounts/login/` | ورود کاربر به سیستم و ثبت لاگ |
| `accounts` | `logout_view` | `/accounts/logout/` | خروج کاربر از سیستم |
| `accounts` | `verify_email_view` | `/accounts/verify/<uidb64>/<token>/` | اعتبارسنجی توکن و تایید ایمیل |
| `accounts` | `resend_verification_view` | `/accounts/resend-verification/` | ارسال مجدد لینک تایید ایمیل |
| `accounts` | `dashboard_view` | `/accounts/dashboard/` | داشبورد اختصاصی فروشنده و خریدار |
| `catalog` | `product_list` | `/` | نمایش هیرو، فیلتر پیشرفته، کوکی و Pagination |
| `catalog` | `product_detail` | `/product/<pk>/` | جزئیات لوکس، تایمر شمارش معکوس، پیشنهادها و Session |
| `catalog` | `product_create` | `/product/create/` | ثبت خودروی جدید توسط فروشنده |
| `catalog` | `my_products` | `/product/my/` | مشاهده خودروهای ثبت‌شده توسط فروشنده |
| `auctions` | `place_bid` | `/auctions/bid/<product_id>/` | ثبت و اعتبارسنجی پیشنهاد قیمت (POST) |
| `orders` | `buy_direct` | `/orders/buy/<product_id>/` | خرید نقدی خودروی فروش مستقیم (POST) |
| `orders` | `finalize_auction` | `/orders/finalize/<product_id>/` | نهایی کردن مزایده و ثبت سفارش برنده (POST) |
| `orders` | `my_orders` | `/orders/my/` | نمایش تاریخچه سفارش‌های خریدار |