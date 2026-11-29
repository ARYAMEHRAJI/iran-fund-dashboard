# داشبورد صندوق‌های سرمایه‌گذاری ایران

یک داشبورد فارسی برای بررسی صندوق‌ها و داده‌های بازار سرمایه ایران؛ با کد ساده، توضیحات فارسی و بخش‌بندی مشخص.

## امکانات فعلی

- دریافت فهرست صندوق‌ها از فیپیران با کتابخانه Fima
- جست‌وجو و فیلتر صندوق‌ها
- نمایش همه ستون‌هایی که منبع در فهرست برمی‌گرداند
- نمایش تاریخچه NAV و ترکیب دارایی در صورت وجود داده
- محاسبه تقریبی بازده از تاریخچه NAV
- نمودار NAV
- دریافت گزارش پرتفوی سهامی برخی صندوق‌ها از کدال با Codalpy
- دریافت تاریخچه قیمت از چند کتابخانه جایگزین: Fima، yfinance-ir، iranquant، finpy-tse، pytsetmc-api، pytse-client و oxtapus
- دریافت دیده‌بان اختیار معامله با Fima
- دریافت صورت‌های مالی و اطلاعیه‌های کدال با Alilnvest-Codal
- خروجی CSV

## اجرای ساده

### انتشار آنلاین

1. وارد https://share.streamlit.io شوید.
2. با GitHub وارد شوید.
3. روی Create app بزنید.
4. مخزن `ARYAMEHRAJI/iran-fund-dashboard` را انتخاب کنید.
5. شاخه `main` و فایل `app.py` را انتخاب کنید.
6. روی Deploy بزنید.

### اجرا روی کامپیوتر

Python نسخه ۳.۱۰ یا جدیدتر:

```bash
pip install -r requirements.txt
streamlit run app.py
```

برای نصب کتابخانه‌های جایگزین (ترجیحاً Python 3.11 یا جدیدتر):

```bash
pip install -r requirements-extra.txt
```

نصب کتابخانه‌های جایگزین اجباری نیست. اگر نصب نشده باشند، برنامه پیام روشن نشان می‌دهد.

برای کتابخانه‌هایی که به Python 3.12 یا بالاتر نیاز دارند:

```bash
pip install -r requirements-python312.txt
```

## منابع داده

فایل [SOURCES.md](SOURCES.md) فهرست منابع، کتابخانه‌ها، مخازن GitHub و وضعیت اتصال آن‌ها را توضیح می‌دهد.

### منابع اصلی

- Fima: فهرست صندوق‌های فیپیران، NAV و ترکیب دارایی؛ همچنین داده‌های TSETMC، TGJU، اختیار و کدال.
- Codalpy: گزارش پرتفوی ماهانه صندوق‌ها از کدال.

### منابع جایگزین

- yfinance-ir
- iranquant
- finpy-tse
- pytsetmc-api
- pytse-client
- oxtapus

این منابع در صفحه «منابع دیگر بازار» قابل انتخاب هستند. برای نصب آن‌ها از requirements-extra.txt استفاده کنید.

## محدودیت‌های مهم

- همه صندوق‌ها تاریخچه NAV یا ترکیب دارایی منتشر نمی‌کنند.
- بعضی منابع TSETMC از IP ایران بهتر یا فقط از IP ایران در دسترس هستند.
- Aress SDK به کلید API نیاز دارد و در نسخه فعلی به‌صورت بسته اختیاری فهرست شده است.
- سرورهای MCP مثل fipiran-mcp و codal-mcp برنامه مستقل هستند و برای اجرای آن‌ها میزبان MCP جداگانه لازم است.
- بسته tseopt به Python 3.12 یا بالاتر نیاز دارد.
- کتابخانه‌های JavaScript مثل tsetmc-client مستقیماً در برنامه پایتون اجرا نمی‌شوند.
- بازده محاسبه‌شده از NAV، بازده رسمی و بازده قیمت بازار ETF لزوماً یکسان نیست.
- داده‌های مفقود صفر نمی‌شوند و داده ساختگی ساخته نمی‌شود.

## ساختار فایل‌ها

```
iran-fund-dashboard/
├── app.py
├── market_sources.py
├── requirements.txt
├── requirements-extra.txt
├── SOURCES.md
├── requirements-python312.txt
└── README.md
```

این پروژه ابزار مشاهده و تحلیل داده است و توصیه خرید یا فروش نیست.


## داشبورد GitHub Pages

نسخه استاتیک داشبورد در پوشه `docs/` قرار دارد و فقط اطلاعات صندوق‌ها را از فیپیران نمایش می‌دهد.

### فعال‌سازی انتشار رایگان

1. وارد بخش [Settings → Pages](https://github.com/ARYAMEHRAJI/iran-fund-dashboard/settings/pages) شوید.
2. در قسمت **Build and deployment**، گزینه **GitHub Actions** را برای Source انتخاب کنید.
3. به بخش [Actions](https://github.com/ARYAMEHRAJI/iran-fund-dashboard/actions) بروید و اجرای **Test FIPIRAN and deploy dashboard** را بررسی کنید.
4. پس از پایان موفق مرحله انتشار، نشانی سایت به شکل زیر خواهد بود:

   https://aryamehraji.github.io/iran-fund-dashboard/

### آزمایش اتصال فیپیران

فایل `scripts/fetch_fipiran.py` فقط تابع `get_all_funds` از کتابخانه Fima را اجرا می‌کند. نتیجه در `docs/data/funds.json` ذخیره می‌شود. GitHub Actions این آزمایش را هنگام هر Push، به‌صورت دستی و هر شش ساعت اجرا می‌کند.

اگر دریافت جدید شکست بخورد، آخرین داده موفق حفظ می‌شود و خطای آخرین تلاش در داشبورد نمایش داده خواهد شد. اجرای GitHub Actions از زیرساخت خود GitHub استفاده می‌کند؛ بنابراین موفقیت آن برای اتصال به فیپیران هنوز باید در اولین اجرا تأیید شود.

**توجه:** داشبورد GitHub Pages استاتیک است و خودش Python اجرا نمی‌کند. دریافت اطلاعات فقط در GitHub Actions انجام می‌شود. اطلاعات منتشرشده در GitHub Pages عمومی هستند.
