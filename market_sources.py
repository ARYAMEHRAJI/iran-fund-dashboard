# توابع ساده برای دریافت تاریخچه قیمت از چند منبع
# هر منبع فقط وقتی انتخاب شود که کتابخانه آن نصب شده باشد.

import pandas as pd


def get_history(source, symbol, start_date, end_date):
    # منبع اول: Fima و داده‌های TSETMC
    if source == "Fima":
        from fima import get_ticker_historical_data
        data = get_ticker_historical_data(ticker=symbol)

    # منبع دوم: yfinance-ir
    elif source == "yfinance-ir":
        import yfinance_ir as yf
        data = yf.Ticker(symbol).history(period="5y")

    # منبع سوم: iranquant
    elif source == "iranquant":
        import iranquant as iq
        data = iq.history(symbol, adjust="all")

    # منبع چهارم: finpy-tse
    elif source == "finpy-tse":
        import finpy_tse as fpy
        data = fpy.Get_Price_History(
            stock=symbol,
            start_date=start_date,
            end_date=end_date,
            adjust_price=True,
            double_date=True
        )

    # منبع پنجم: pytsetmc-api
    elif source == "pytsetmc-api":
        from pytsetmc_api import TSETMCClient
        client = TSETMCClient()
        data = client.get_price_history(
            stock=symbol,
            start_date=start_date,
            end_date=end_date,
            adjust_price=True,
            double_date=True
        )

    # منبع ششم: pytse-client
    elif source == "pytse-client":
        import pytse_client as tse
        data = tse.Ticker(symbol).history

    # منبع هفتم: oxtapus
    elif source == "oxtapus":
        import oxtapus as ox
        data = ox.tsetmc.daily_prices(
            symbols=[symbol],
            start=start_date.replace("-", "/"),
            end=end_date.replace("-", "/")
        )
        if hasattr(data, "to_pandas"):
            data = data.to_pandas()

    else:
        raise ValueError("منبع داده انتخاب‌شده شناخته نشد.")

    # همه خروجی‌ها را به جدول Pandas تبدیل می‌کنیم
    if data is None:
        return pd.DataFrame()

    if not isinstance(data, pd.DataFrame):
        if hasattr(data, "to_pandas"):
            data = data.to_pandas()
        else:
            data = pd.DataFrame(data)

    return data
