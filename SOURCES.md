# فهرست منابع داده پروژه

این پروژه از چند منبع برای پوشش صندوق‌ها و بازار سرمایه ایران استفاده می‌کند. کدها عمداً ساده نوشته شده‌اند و توضیحات داخل فایل‌ها فارسی است.

## منابع متصل به داشبورد

| منبع | کاربرد | وضعیت اتصال |
|---|---|---|
| Fima / فیپیران | فهرست صندوق‌ها، NAV، ترکیب دارایی، داده‌های TSETMC، TGJU و اختیار | فعال |
| Codalpy | دریافت گزارش ماهانه پرتفوی صندوق از کدال | فعال |
| yfinance-ir | تاریخچه نماد، اطلاعات بازار، داده‌های کدال و TGJU | انتخابی در صفحه «منابع دیگر بازار» |
| iranquant | تاریخچه قیمت، داده حقیقی/حقوقی، دیده‌بان و تحلیل کمی | انتخابی در صفحه «منابع دیگر بازار» |
| finpy-tse | تاریخچه قیمت و شاخص‌های بازار | انتخابی در صفحه «منابع دیگر بازار» |
| pytsetmc-api | تاریخچه قیمت، شاخص، دیده‌بان و معاملات | انتخابی در صفحه «منابع دیگر بازار» |
| pytse-client | تاریخچه قیمت، NAV نمادهای صندوق و داده حقیقی/حقوقی | انتخابی در صفحه «منابع دیگر بازار» |
| oxtapus | تاریخچه قیمت TSETMC و ارز/طلا از TGJU | انتخابی در صفحه «منابع دیگر بازار» |

برای نصب منابع انتخابی:
```bash
pip install -r requirements-extra.txt
```

## کتابخانه‌های تکمیلی

| نام | کاربرد | وضعیت |
|---|---|---|
| codal-tsetmc | دریافت داده کدال و بورس برای تحلیل بنیادی | در فایل requirements-python312.txt؛ نیازمند Python 3.12+ |
| Alilnvest-Codal | جست‌وجو و پردازش اطلاعیه‌ها و صورت‌های مالی کدال | در فهرست نصب اختیاری؛ هنوز رابط اختصاصی داخل داشبورد ندارد |
| aress-sdk | دریافت داده از سرویس Aress | اختیاری؛ نیازمند کلید API |
| tseopt | داده‌های اختیار معامله | در فایل نصب جداگانه؛ نیازمند Python 3.12 یا بالاتر |

## سرورهای MCP

این موارد کتابخانه معمولی نیستند؛ سرور MCP هستند و باید با میزبان MCP جداگانه اجرا شوند. به همین دلیل در requirements برنامه Streamlit نصب نمی‌شوند.

- fipiran-mcp: جست‌وجو، جزئیات، NAV، بازده، اندازه صندوق و مقایسه صندوق‌ها
- tsetmc-mcp: قیمت‌ها، شاخص‌ها، دیده‌بان و معاملات
- codal-mcp: اطلاعیه‌ها و صورت‌های مالی کدال
- iran-bourse-mcp: مجموعه ابزارهای داده بورس، کدال، صندوق‌ها، اختیار و دیده‌بان
- iran-brokers-mcp: داده‌های صندوق‌ها، سهام، اختیار، اوراق و اطلاعیه‌ها از ابزارهای کارگزاری

## ابزارهای JavaScript

این ابزارها برای Node.js یا مرورگر ساخته شده‌اند و مستقیم داخل پایتون اجرا نمی‌شوند:

- tsetmc-client: https://github.com/shahradelahi/tsetmc-client
- tse-client: https://github.com/m-ahmadi/tse-client

## مخازن GitHub و پروژه‌های مرجع

- yfinance-ir: https://github.com/Fazel94/yfinance-ir
- pytsetmc-api: https://github.com/mshojaei77/pytsetmc-api
- finpy-tse: https://github.com/ARahimiQuant/finpy-tse
- pytse-client: https://github.com/Glyphack/pytse-client
- oxtapus: https://github.com/yghaderi/oxtapus
- codal-tsetmc: https://github.com/mohsenebrahimyir/codal-tsetmc
- fipiran-mcp: https://github.com/sepehr071/fipiran-mcp
- iran-brokers-mcp: https://github.com/sepehr071/iran-brokers-mcp
- iran-bourse-mcp: https://github.com/msmahdinejad/iran-bourse-mcp
- codal-mcp: https://github.com/sepehr071/codal-mcp
- tsetmc-mcp: https://github.com/sepehr071/tsetmc-mcp
- codal_funds: https://github.com/Aghpour/codal_funds (اسکریپت دریافت صورت وضعیت پرتفوی ماهانه صندوق‌ها؛ منطق مشابه در صفحه Codalpy وجود دارد)
- Codal-site-crawl: https://github.com/Mahdi-Babalou/Codal-site-crawl (مخزن خزش کدال؛ README فعلی راهنمای کافی برای اتصال مستقیم ارائه نمی‌کند)
- tse-market-data: https://github.com/BabakEslami/tse-market-data (مستندات endpointهای غیررسمی TSETMC و webgw؛ فعلاً به‌عنوان مرجع فنی نگهداری می‌شود)
- Alilnvest-Codal: https://github.com/Alilnvest/Alinvest-Codal (صورت سود و زیان، ترازنامه، جریان وجوه نقد و جست‌وجوی اطلاعیه‌ها؛ در تب کدال قابل انتخاب است)

## نصب کتابخانه‌های نیازمند Python 3.12

بسته tseopt به Python 3.12 یا بالاتر نیاز دارد:
```bash
pip install -r requirements-python312.txt
```

## نکات مهم

- نصب همه کتابخانه‌ها در محیط اصلی اجباری نیست؛ نسخه‌های متفاوت ممکن است با هم ناسازگار باشند.
- برای منابع اختیاری بهتر است Python 3.11 یا جدیدتر داشته باشید.
- Aress SDK به کلید API معتبر نیاز دارد.
- سرورهای MCP در Streamlit Cloud بدون راه‌اندازی میزبان MCP جداگانه اجرا نمی‌شوند.
- بعضی endpointهای TSETMC فقط از IP ایران پاسخ می‌دهند؛ اجرای خارجی ممکن است با خطای شبکه مواجه شود.
- واحد پول، تقویم و روش تعدیل منابع مختلف یکسان نیست؛ قبل از مقایسه باید کنترل شوند.
- داده مفقود صفر نیست. برنامه نباید مقدار ساختگی بسازد یا بدون بررسی، خروجی دو منبع را جایگزین هم کند.
