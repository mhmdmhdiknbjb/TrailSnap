# کاتالوگ برنامه‌ریزی تهران

کاتالوگ شامل مکان، رویداد و سانس است. هر شناسه در محدودهٔ منبع خودش یکتاست. مکان می‌تواند چند مرجع داشته باشد. دادهٔ هر مرجع مکان جدا از رکورد اصلی ذخیره می‌شود. در جست‌وجو، مکان از منبع اصلی‌اش و مراجع تکمیلی از منابع فعال خوانده می‌شوند. غیرفعال‌کردن منبع دادهٔ آن را پاک نمی‌کند.

## نسخهٔ قابل دانلود کاتالوگ

فایل [`tehran-catalog.sqlite`](tehran-catalog.sqlite) نسخهٔ خواندنی کاتالوگ عمومی در ۱۰ آذر ۱۴۰۵ (۱ دسامبر ۲۰۲۶) است. آن را با هر ابزار SQLite باز کنید. نماهای `catalog_places_with_addresses`، `catalog_events_with_addresses` و `catalog_sessions_with_addresses` نشانی‌های ثبت‌شده را کنار داده‌های مربوط نشان می‌دهند. قیمت‌های سانس به تومان‌اند و مقدار خالی یعنی قیمت از منبع دریافت نشده است.

برای تهیهٔ نسخهٔ تازه، فرمان زیر را از `package/server` روی پایگاه SQLite سرویس اجرا کنید. فایل مبدأ به‌صورت فقط‌خواندنی باز می‌شود. فایل مقصد فقط شامل جداول کاتالوگ است و مقادیر قفل زمان‌بندی و گزارش‌های اجرا را ندارد.

```powershell
python catalog/export_snapshot.py ./data/app.sqlite ./data/tehran-catalog-export.sqlite
```

داده‌های جغرافیایی OpenStreetMap و داده‌های مشتق‌شده از آن در این فایل با مجوز ODbL 1.0 و انتساب © OpenStreetMap contributors منتشر می‌شوند. داده‌های IRTourism بر اساس مجوز Apache 2.0 منبع ارائه می‌شوند. منبع رویدادها و سانس‌ها در ستون `source_key` و پیوند اصلی در `url` مشخص است. [انتساب OpenStreetMap](https://www.openstreetmap.org/copyright) · [مجوز ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [IRTourism](https://huggingface.co/datasets/parsi-ai-nlpclass/IRTourism) · [مجوز Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0)

## راه‌اندازی

فرمان‌ها را از `package/server` و در محیط پایتون سرویس اجرا کنید. برای واردکنندهٔ PBF، `osmium` و `shapely` لازم‌اند. برای تاریخ شمسی `jdatetime` و در محیط‌های بدون پایگاه زمانی سیستم، از جمله ویندوز، `tzdata` نصب کنید.

```powershell
python -m pip install "osmium>=4.0" "shapely>=2.0" jdatetime tzdata
$env:TS_DB_URL = 'sqlite:///./data/tehran-catalog.sqlite'
python -m alembic -c alembic_sqlite.ini upgrade head
```

برای PostgreSQL، آدرس همان پایگاه را در `TS_DB_URL` بگذارید و `python -m alembic upgrade head` را اجرا کنید. در اجرای API از همان پایگاه استفاده کنید.

## مکان‌های تهران

```powershell
python -m app.service.catalog_cli import geofabrik --file ./data/iran.osm.pbf --download
python -m app.service.catalog_cli import geofabrik --file ./data/iran.osm.pbf
python -m app.service.catalog_cli import irtourism --file ./data/irtourism.csv --download
python -m app.service.catalog_cli import irtourism --file ./data/irtourism.csv
```

- فیلتر نهایی PBF اجتماع چندضلعی‌های ۲۲ منطقهٔ شهرداری تهران است. شناسه‌های روابط در `app/service/catalog_osm.py` فهرست شده‌اند. هندسهٔ روابط به‌طور پیش‌فرض از همان فایل PBF خوانده می‌شود و نبود هر منطقه اجرای واردکننده را متوقف می‌کند. در صورت تهیهٔ نسخهٔ آرشیویِ همین روابط، `--boundary ./data/tehran-districts.geojson` فایل GeoJSON دارای `properties.osm_id` را می‌پذیرد. مستطیل اولیه فقط پیش‌فیلتر پردازش است. [نمونهٔ روابط مناطق تهران در OSM](https://www.openstreetmap.org/relation/6728830) · [نسخهٔ GeoJSON برای بررسی مرجع](https://github.com/sadegh-khan/tehran-map-geojson/blob/main/tehran-areas-22-polygon.geojson)
- مکان OSM با شناسهٔ `node/…`، `way/…` یا `relation/…` ذخیره می‌شود. مکان سطحی نقطهٔ نماینده‌ای روی سطح خودش دارد. فقط اشیای نام‌دار با تگ قابل نگاشت وارد می‌شوند. نشانی، محله و ساعت کاری از تگ منبع می‌آیند. هنگام نمایش یا انتشار داده باید انتساب «© OpenStreetMap contributors» و لینک مجوز را همراه آن ارائه کرد. پیش از بازنشر پایگاه مشتق‌شده، شرایط ODbL دربارهٔ انتساب و اشتراک همسان را بررسی کنید. [Geofabrik ایران](https://download.geofabrik.de/asia/iran/) · [انتساب و مجوز OpenStreetMap](https://www.openstreetmap.org/copyright)
- IRTourism فقط ردیف‌های شهر تهران و فیلدهای شناسه، نام، نشانی و لینک موجود را وارد می‌کند. ستون مقاله ذخیره نمی‌شود. تطبیق نیازمند نام نرمال‌شده و نشانی همسان یا مختصات نزدیک است. موارد هم‌نام با شواهد ناکافی مستقل می‌مانند و شمار و نمونهٔ آن‌ها در گزارش اجرا می‌آید. ردیف بدون مختصات در جست‌وجوی فاصله‌ای نمایش داده نمی‌شود. [IRTourism](https://huggingface.co/datasets/parsi-ai-nlpclass/IRTourism)
- نشان منبع اختیاری برای تکمیل یا تأیید مکان است. برای اتصال، کلید و شرایط مجاز استفاده و ذخیرهٔ داده باید فراهم باشد.

## رویداد و سانس

```powershell
python -m app.service.catalog_cli import davvvat --file catalog/davvvat-2026-12-01.json
python -m app.service.catalog_cli import tiwall --file ./data/tiwall-verified.json
python -m app.service.catalog_cli import cinematicket --file ./data/cinematicket-verified.json
```

دعوت به‌طور پیش‌فرض از صفحات عمومی و دادهٔ ساخت‌یافتهٔ آن‌ها خوانده می‌شود. `python -m app.service.catalog_cli import davvvat` دریافت زنده را بلافاصله اجرا می‌کند. مسیرهای مجاز طبق `robots.txt` بررسی می‌شوند. فقط رویداد حضوری تهران با زمان آینده وارد می‌شود. بازهٔ چندروزه به سانس‌های فرضی تبدیل نمی‌شود.

مسیر فایل JSON و CSV دعوت هم در دسترس است. فایل JSON بازبینی‌شده در این پوشه نمونهٔ قرارداد است. CSV ستون‌های اجباری `city,event_id,title,category,source_url` دارد. برای سانس، `session_id,starts_at` را اضافه کنید. ستون‌های اختیاری شامل `venue_name,ends_at,calendar,price_unit,price,price_min,price_max,sale_status,ticket_url` هستند. در JSON، `places`، `events` و `sessions` آرایه‌اند و `city` باید تهران باشد. برای هر سانس شناسهٔ پایدار را پس از تغییر ساعت یا قیمت حفظ کنید.

مقدار تاریخ بدون offset با `Asia/Tehran` تفسیر می‌شود. `calendar` پیش‌فرض `gregorian` است و برای شمسی `jalali` بگذارید. زمان در پایگاه به ثانیهٔ UTC و در پاسخ API با ISO 8601 UTC ذخیره یا عرضه می‌شود. `price_unit` برابر `toman` یا `rial` است. برای قیمت دقیق `price` و برای بازه `price_min` و `price_max` را به کار ببرید. صفر قیمت رایگان است و فیلد خالی یعنی قیمت اعلام نشده. `sale_status` فقط در صورت اعلام منبع با یکی از مقادیر `on_sale`، `sold_out`، `closed`، `cancelled` یا `announced` پر می‌شود.

اتصال‌های تیوال و سینماتیکت فقط‌خواندنی‌اند. برای فعال‌کردن MCP، پس از فراهم‌شدن دسترسی و مجوز لازم، فرمان سرویس را در متغیر `PLANNER_CATALOG_TIWALL_MCP_COMMAND` یا `PLANNER_CATALOG_CINEMATICKET_MCP_COMMAND` به‌صورت آرایهٔ JSON شامل executable و آرگومان‌ها بگذارید. تأیید مجوز همان منبع با `PLANNER_CATALOG_<SOURCE>_MCP_AUTHORIZED=1` ثبت می‌شود. سپس `python -m app.service.catalog_cli import tiwall --days 7` یا فرمان معادل سینماتیکت را اجرا کنید. تیوال از `tw_events`، `tw_event` و `tw_sessions` می‌خواند. سینماتیکت شناسهٔ تهران را از `ct_cities` می‌گیرد و با `ct_cinemas`، `ct_film` و `ct_showtimes` سانس‌های سینماهای همان شهر را جدا می‌کند. فهرست فیلم‌های سراسری فقط برای شناسایی نامزدها استفاده می‌شود. لینک و قیمت سانس دربارهٔ ظرفیت صندلی ادعایی ندارند. [تیوال](https://github.com/sepehr071/tiwall-mcp) · [سینماتیکت](https://glama.ai/mcp/servers/sepehr071/cinematicket-mcp) · [دعوت](https://davvvat.ir/explore?category=events)

پیش‌نمایش لوکال با انتشار `0.1.0` هر دو اتصال‌دهنده راه‌اندازی شده است. این انتشارها مجوز MIT دارند. دو نمونهٔ مقدار فرمان شامل `["uvx","--from","tiwall-mcp==0.1.0","tiwall-mcp"]` و `["uvx","--from","cinematicket-mcp==0.1.0","cinematicket-mcp"]` هستند. اگر فیلتر بازهٔ تیوال خالی برگردد، واردکننده تاریخ سانس‌های حداکثر ۲۴ نمایش اخیر تهران را جداگانه بررسی می‌کند. [مجوز نسخهٔ تیوال](https://github.com/sepehr071/tiwall-mcp/blob/v0.1.0/LICENSE) · [مجوز نسخهٔ سینماتیکت](https://github.com/sepehr071/cinematicket-mcp/blob/v0.1.0/LICENSE)

## جست‌وجو و به‌روزرسانی

در سرور اصلی درخواست‌ها با Bearer token حساب فعال ارسال می‌شوند. نمونه‌ها از مسیر مستقیم API هستند. در پیش‌نمایش Vite، در صورت اتصال به همین سرور، پیشوند `/api` را اضافه کنید.

```text
GET /planner/catalog/places?category=cinema&lat=35.701&lon=51.409&radius_km=4
GET /planner/catalog/places?activity=arts&neighborhood=سنایی
GET /planner/catalog/sessions?day=2026-12-03&category=workshop&max_price_toman=0
GET /planner/catalog/events?day=2026-12-03&activity=arts
GET /planner/catalog/sources
```

فیلتر محدودهٔ مکانی چهار مقدار `north,south,east,west` می‌گیرد. فیلتر `day` تاریخ میلادیِ روز تهران را می‌پذیرد. بودجه با سقف اعلام‌شدهٔ قیمت مقایسه می‌شود، پس سانس با قیمت نامشخص از نتیجهٔ بودجه‌دار حذف می‌شود. سانس گذشته و لغوشده در نتایج پیشنهادپذیر نمایش داده نمی‌شود. حذف یک سانس از پاسخ منبع، وضعیتش را تغییر نمی‌دهد.

نشانی محل برگزاری در `planner_catalog_sessions.venue_address` و پاسخ `/sessions` قابل مشاهده است. یک فیلم یا رویداد می‌تواند چند سالن و چند نشانی داشته باشد. اگر منبع نشانی سانس را نگفته، API از نشانی مستند مکان متصل استفاده می‌کند. در ورود OSM، نشانی کامل ساختمان فقط برای مکان نقطه‌ای داخل همان ساختمان قابل استفاده است و لینک ساختمان در `source_fields.address_reference` ذخیره می‌شود. موارد بدون نشانی مستند خالی می‌مانند.

هر اجرا شمار ثبت، به‌روزرسانی، تکرار و رد را در خروجی و پایگاه گزارش می‌کند. خطای دریافت دادهٔ پیشین را نگه می‌دارد. `/sources` نتیجهٔ آخرین اجرا و زمان آخرین اجرای موفق را نشان می‌دهد. برای توقف نمایش یک منبع، `python -m app.service.catalog_cli disable tiwall` را اجرا کنید و برای بازگرداندن آن از `enable` استفاده کنید.

دریافت منابع رویدادِ پیکربندی‌شده چند ثانیه پس از شروع سرویس و سپس هر ۱۵ دقیقه بررسی می‌شود. جست‌وجوی رویداد یا سانس، برای منبعی که داده‌اش بیش از پنج دقیقه پیش دریافت شده، همگام‌سازی پس‌زمینه را درخواست می‌کند. `POST /planner/catalog/refresh` هم همگام‌سازی را درخواست می‌کند و وضعیت منابع را با پاسخ `202` برمی‌گرداند. `GET /planner/catalog/sources` با فیلد `refreshing` وضعیت انجام کار را نشان می‌دهد. در طول دریافت، API دادهٔ قبلی را در دسترس نگه می‌دارد.

مقدار `PLANNER_CATALOG_<SOURCE>_CRON` زمان‌بندی دوره‌ای را تغییر می‌دهد و مقدار `off` دریافت خودکار را خاموش می‌کند. مسیر `PLANNER_CATALOG_<SOURCE>_FILE` منبع فایل را جایگزین دریافت زنده می‌کند. دانلود دوره‌ای Geofabrik و IRTourism با تنظیم cron، مسیر فایل و `PLANNER_CATALOG_<SOURCE>_DOWNLOAD=1` فعال می‌شود. زمان cron تابع منطقهٔ زمانی فرایند scheduler است.
