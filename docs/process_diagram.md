# نمودار فرآیندهای وب‌سایت فروش و مزایده کالا

## نمودار کلی Process Diagram

```mermaid
flowchart TD
    A["Guest User"] <-- B["Register or Login (accounts)"]
    B <-- C{"User Role"}

    C <--|"Seller"| D["Seller Dashboard"]
    D <-- E["Create Product (catalog)"]
    E <-- F{"Sale Type"}
    F <--|"Direct Sale"| G["Publish Direct Sale Product"]
    F <--|"Auction"| H["Set Auction Start and End Time"]
    D <-- I["View My Products and Bids"]

    C <--|"Buyer"| J["Browse and Search Products (catalog)"]
    J <-- K["View Product Details"]
    K <-- L{"Sale Type"}
    L <--|"Direct Sale"| M["Create Direct Order (orders)"]
    L <--|"Active Auction"| N["Place Bid (auctions)"]
    N <-- O{"Auction Ended?"}
    O <--|"Yes"| P["Select Winner and Create Order (orders)"]
    P <-- Q["View Auction Result"]
```

## فرآیندهای وب‌سایت به تفکیک وب‌اپلیکیشن

1. **اپلیکیشن `accounts`:** ثبت‌نام (خریدار/فروشنده)، ورود، خروج، مدیریت پروفایل و تایید ایمیل/پیامک (فاز ۴).
2. **اپلیکیشن `catalog`:** مدیریت دسته‌بندی‌ها، ثبت کالا توسط فروشنده، تعیین فروش مستقیم یا مزایده و زمان‌بندی آن، جستجو و فیلتر کالاها بر اساس عنوان و دسته‌بندی، نمایش جزئیات و کالاهای مشابه.
3. **اپلیکیشن `auctions`:** ثبت پیشنهاد قیمت برای کالاهای مزایده‌ای فعال، بررسی بالاتر بودن پیشنهاد از قیمت پایه و بالاترین پیشنهاد قبلی، نمایش تاریخچه پیشنهادها و تعیین برنده پس از پایان زمان مزایده.
4. **اپلیکیشن `orders`:** ایجاد سفارش خرید مستقیم، ایجاد سفارش برنده مزایده، تغییر وضعیت سفارش و نمایش تاریخچه سفارش‌ها.