# داشبورد ساده صندوق‌های سرمایه‌گذاری ایران
# کد عمداً ساده نوشته شده تا خواندن و تغییر آن راحت باشد.

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="داشبورد صندوق‌های ایران",
    page_icon="📊",
    layout="wide"
)

# ظاهر فارسی و راست‌چین
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;700&display=swap');
html, body, [class*="css"], [class*="st-"] {
    font-family: Vazirmatn, sans-serif;
}
.block-container {direction: rtl; text-align: right;}
[data-testid="stSidebar"] {direction: rtl; text-align: right;}
</style>
""", unsafe_allow_html=True)

st.title("📊 داشبورد صندوق‌های سرمایه‌گذاری ایران")
st.caption("اطلاعات صندوق‌ها، NAV، بازده تاریخی، ترکیب دارایی و گزارش پرتفوی")

# --------------------------------------------------
# دریافت اطلاعات از فیپیران و سایت صندوق‌ها
# --------------------------------------------------

@st.cache_data(ttl=1800)
def get_funds():
    # منبع اول: فهرست فیپیران
    from fima import get_all_funds
    return get_all_funds()

@st.cache_data(ttl=1800)
def get_funds_tsetmc():
    # منبع دوم: فهرست صندوق‌ها از سامانه بورس
    from fima import get_tsetmc_fund_types, get_tsetmc_funds

    fund_types = get_tsetmc_fund_types()
    all_funds = []
    errors = []

    for _, fund_type in fund_types.iterrows():
        # گروه صفر در مستندات Fima یک گزینه داخلی است و ممکن است خطا بدهد
        group_id = fund_type.get("FundTypeID")
        group_name = fund_type.get("FundTypeName")

        if str(group_id) == "0" or pd.isna(group_name):
            continue

        try:
            # استفاده از نام فارسی گروه مطابق راهنمای رسمی Fima
            group_funds = get_tsetmc_funds(str(group_name))
            if group_funds is not None and not group_funds.empty:
                all_funds.append(group_funds)
        except Exception as error:
            errors.append(f"{group_name}: {error}")

    if not all_funds:
        raise RuntimeError("فهرست صندوق‌ها از TSETMC هم دریافت نشد. " + " | ".join(errors[:3]))

    # گروه‌های مختلف را در یک جدول جمع می‌کنیم
    result = pd.concat(all_funds, ignore_index=True)
    if "FundName" in result.columns:
        result = result.drop_duplicates(subset=["FundName"], keep="first")
    return result

@st.cache_data(ttl=1800)
def get_nav(fund_name, fund_type=None):
    # ابتدا تاریخچه NAV فیپیران را امتحان می‌کنیم
    try:
        from fima import get_daily_navs
        nav = get_daily_navs(fund_name)
        if nav is not None and not nav.empty:
            return nav
    except Exception:
        pass

    # اگر فیپیران در دسترس نبود، تاریخچه را از TSETMC می‌گیریم
    from fima import get_tsetmc_fund_details
    details = get_tsetmc_fund_details(fund_name, fund_type=fund_type)
    return pd.DataFrame(details.get("Stats") or [])

@st.cache_data(ttl=1800)
def get_assets(fund_name):
    from fima import get_daily_asset_allocation
    return get_daily_asset_allocation(fund_name)

# تبدیل مقدار به عدد برای محاسبات
def to_number(series):
    return pd.to_numeric(series, errors="coerce")

# پیدا کردن ستون عددی NAV
def find_nav_column(data):
    names = ["NAV", "NetAssetValue", "UnitNAV", "NormalNAV",
             "StatisticalNAV", "ClosingPrice", "Price"]
    for name in names:
        if name in data.columns:
            return name

    numeric = data.select_dtypes(include="number").columns.tolist()
    if numeric:
        return numeric[0]
    return None

# محاسبه بازده از تاریخچه NAV
def calculate_return(data, column, days):
    values = to_number(data[column]).dropna()
    if len(values) <= days:
        return None
    old_value = values.iloc[-(days + 1)]
    new_value = values.iloc[-1]
    if old_value == 0:
        return None
    return (new_value / old_value - 1) * 100


# صفحه منابع جایگزین؛ حتی اگر فیپیران قطع باشد کار می‌کند
def show_other_sources():
    st.subheader("دریافت تاریخچه قیمت از منابع مختلف")
    st.write("اگر یک منبع پاسخ نداد، منبع دیگری را امتحان کنید.")

    symbol = st.text_input("نماد بورسی", value="اهرم", key="market_symbol")
    source = st.selectbox(
        "منبع دریافت اطلاعات",
        ["Fima", "yfinance-ir", "iranquant", "finpy-tse",
         "pytsetmc-api", "pytse-client", "oxtapus"]
    )

    col1, col2 = st.columns(2)
    with col1:
        start_date = st.text_input("از تاریخ شمسی", value="1404-01-01", key="market_start")
    with col2:
        end_date = st.text_input("تا تاریخ شمسی", value="1405-09-08", key="market_end")

    if st.button("دریافت تاریخچه از منبع انتخاب‌شده", key="get_market_history"):
        try:
            from market_sources import get_history
            with st.spinner("در حال دریافت اطلاعات..."):
                history = get_history(source, symbol, start_date, end_date)

            if history is None or history.empty:
                st.warning("از این منبع داده‌ای دریافت نشد.")
            else:
                st.success(f"{len(history):,} ردیف دریافت شد.")
                st.dataframe(history, use_container_width=True, hide_index=True)
                st.download_button(
                    "دانلود تاریخچه CSV",
                    history.to_csv(index=False).encode("utf-8-sig"),
                    file_name=f"{symbol}_history.csv",
                    mime="text/csv"
                )
                number_columns = history.select_dtypes(include="number").columns.tolist()
                if number_columns:
                    column = st.selectbox("ستون برای نمودار", number_columns, key="market_chart_column")
                    fig = px.line(history.reset_index(), y=column, title=f"روند {column}")
                    st.plotly_chart(fig, use_container_width=True)

        except ModuleNotFoundError as error:
            st.error("این کتابخانه نصب نیست.")
            st.code("pip install -r requirements-extra.txt")
            st.caption(str(error))
        except Exception as error:
            st.warning("این منبع در حال حاضر اطلاعات نداد.")
            st.write(str(error))

# --------------------------------------------------
# دریافت فهرست صندوق‌ها
# --------------------------------------------------

st.sidebar.header("تنظیمات")
if st.sidebar.button("🔄 دریافت دوباره اطلاعات"):
    st.cache_data.clear()
    st.rerun()

data_source = "فیپیران"

try:
    with st.spinner("در حال دریافت فهرست صندوق‌ها از فیپیران..."):
        funds = get_funds()
except Exception as fipiran_error:
    st.warning("ارتباط با فیپیران برقرار نشد؛ در حال امتحان منبع جایگزین TSETMC هستیم.")
    st.caption("خطای فیپیران: " + str(fipiran_error))
    try:
        with st.spinner("در حال دریافت فهرست صندوق‌ها از TSETMC..."):
            funds = get_funds_tsetmc()
        data_source = "TSETMC"
        st.success("فهرست صندوق‌ها از منبع جایگزین TSETMC دریافت شد.")
    except Exception as tsetmc_error:
        st.error("دریافت فهرست صندوق‌ها از فیپیران و TSETMC ناموفق بود.")
        st.write("خطای TSETMC:", str(tsetmc_error))
        show_other_sources()
        st.stop()

if funds is None or funds.empty:
    st.warning("فهرست صندوقی از فیپیران دریافت نشد.")
    show_other_sources()
    st.stop()

funds = funds.copy()

# نمایش تعداد صندوق‌ها و گروه‌ها
a, b, c = st.columns(3)
a.metric("تعداد صندوق‌ها", f"{len(funds):,}")
if "FundName" in funds.columns:
    b.metric("نام‌های یکتا", f"{funds['FundName'].nunique():,}")
if "FundTypeName" in funds.columns:
    c.metric("گروه‌های صندوق", f"{funds['FundTypeName'].nunique():,}")

st.divider()

# جست‌وجو و فیلتر
st.subheader("جست‌وجو در صندوق‌ها")
col1, col2 = st.columns(2)

with col1:
    search = st.text_input("نام صندوق را بنویسید")

with col2:
    if "FundTypeName" in funds.columns:
        types = ["همه گروه‌ها"] + sorted(
            funds["FundTypeName"].dropna().astype(str).unique().tolist()
        )
        selected_type = st.selectbox("نوع صندوق", types)
    else:
        selected_type = "همه گروه‌ها"

filtered = funds.copy()

if search:
    filtered = filtered[
        filtered["FundName"].astype(str).str.contains(search, na=False)
    ]

if selected_type != "همه گروه‌ها" and "FundTypeName" in filtered.columns:
    filtered = filtered[filtered["FundTypeName"].astype(str) == selected_type]

st.subheader("فهرست صندوق‌ها")
st.caption("منبع فعلی اطلاعات: " + data_source)
st.dataframe(filtered, use_container_width=True, hide_index=True)

if filtered.empty:
    st.warning("صندوقی با این جست‌وجو پیدا نشد.")
    st.stop()

# انتخاب صندوق
names = filtered["FundName"].dropna().astype(str).drop_duplicates().tolist()
default_index = names.index("اهرم") if "اهرم" in names else 0
selected_fund = st.selectbox("صندوق موردنظر را انتخاب کنید", names, index=default_index)

st.divider()
st.header("بررسی صندوق: " + selected_fund)

# اطلاعات پایه از همان ردیف فهرست فیپیران
fund_info = filtered[filtered["FundName"].astype(str) == selected_fund].iloc[0]
selected_fund_type = fund_info.get("FundTypeID", None)

st.subheader("اطلاعات پایه")
st.dataframe(
    pd.DataFrame({"عنوان": fund_info.index, "مقدار": fund_info.values}),
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# تاریخچه NAV
# --------------------------------------------------

tab1, tab2, tab3, tab4 = st.tabs([
    "تاریخچه NAV و بازده",
    "ترکیب دارایی",
    "پرتفوی سهامی کدال",
    "منابع دیگر بازار"
])

with tab1:
    st.subheader("تاریخچه ارزش خالص دارایی‌ها")

    try:
        with st.spinner("در حال دریافت NAV..."):
            nav = get_nav(selected_fund, selected_fund_type)

        if nav is None or nav.empty:
            st.warning("تاریخچه NAV برای این صندوق در دسترس نیست.")
        else:
            nav = nav.copy()

            # داده‌های NAV را از قدیمی به جدید مرتب می‌کنیم
            if "JalaliDate" in nav.columns:
                nav = nav.sort_values("JalaliDate")
            elif "UpdateGregorianDate" in nav.columns:
                nav = nav.sort_values("UpdateGregorianDate")
            elif "GregorianDate" in nav.columns:
                nav = nav.sort_values("GregorianDate")
            else:
                nav = nav.sort_index()

            nav = nav.reset_index()
            st.dataframe(nav, use_container_width=True, hide_index=True)

            nav_column = find_nav_column(nav)

            if nav_column:
                values = to_number(nav[nav_column]).dropna()

                if len(values) > 1:
                    st.subheader("بازده محاسبه‌شده از NAV")
                    r1, r2, r3, r4 = st.columns(4)

                    periods = [
                        ("تقریبی یک‌ماهه", 21),
                        ("تقریبی سه‌ماهه", 63),
                        ("تقریبی شش‌ماهه", 126),
                        ("تقریبی یک‌ساله", 252)
                    ]

                    for box, period in zip([r1, r2, r3, r4], periods):
                        result = calculate_return(nav, nav_column, period[1])
                        box.metric(period[0], "داده کافی نیست" if result is None else f"{result:.2f}%")

                    st.caption("محاسبه بر اساس حدود ۲۱، ۶۳، ۱۲۶ و ۲۵۲ مشاهده معاملاتی است؛ بنابراین ممکن است با بازده رسمی فیپیران تفاوت داشته باشد.")

                    chart = nav.copy()
                    chart[nav_column] = to_number(chart[nav_column])
                    date_column = "JalaliDate" if "JalaliDate" in chart.columns else chart.columns[0]

                    fig = px.line(
                        chart,
                        x=date_column,
                        y=nav_column,
                        title="روند NAV صندوق"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("برای محاسبه بازده، داده کافی وجود ندارد.")
            else:
                st.info("ستون عددی NAV در خروجی پیدا نشد؛ جدول خام در بالا قابل مشاهده است.")

    except Exception as error:
        st.warning("دریافت تاریخچه NAV ناموفق بود.")
        st.write(str(error))

# --------------------------------------------------
# ترکیب دارایی
# --------------------------------------------------

with tab2:
    st.subheader("ترکیب دارایی صندوق")

    try:
        with st.spinner("در حال دریافت ترکیب دارایی..."):
            assets = get_assets(selected_fund)

        if assets is None or assets.empty:
            st.warning("ترکیب دارایی این صندوق در منبع موجود نیست.")
        else:
            st.dataframe(assets, use_container_width=True, hide_index=True)

            if "Weight" in assets.columns:
                labels = [
                    name for name in ["AssetName", "AssetType", "Name", "Title", "Asset"]
                    if name in assets.columns
                ]

                if labels:
                    assets["Weight"] = to_number(assets["Weight"])
                    fig = px.bar(
                        assets,
                        x="Weight",
                        y=labels[0],
                        orientation="h",
                        title="وزن دارایی‌ها"
                    )
                    st.plotly_chart(fig, use_container_width=True)

    except Exception as error:
        st.warning("دریافت ترکیب دارایی ناموفق بود.")
        st.write(str(error))

# --------------------------------------------------
# گزارش پرتفوی سهامی از کدال
# --------------------------------------------------

with tab3:
    st.subheader("گزارش پرتفوی سهامی از کدال")
    st.write("این قسمت برای گزارش پرتفوی سهامی برخی صندوق‌های ETF کاربرد دارد.")

    ticker = st.text_input("نماد یا نام ناشر در کدال", value="اهرم")
    col1, col2 = st.columns(2)

    with col1:
        from_date = st.text_input("از تاریخ شمسی", value="1405-01-01")

    with col2:
        to_date = st.text_input("تا تاریخ شمسی", value="1405-09-08")

    if st.button("دریافت گزارش پرتفوی"):
        try:
            from codalpy import Codal

            with st.spinner("در حال دریافت گزارش از کدال..."):
                codal = Codal(
                    issuer=ticker,
                    from_jdate=from_date,
                    to_jdate=to_date
                )
                portfolio = codal.fund_monthly_portfolio()

            if portfolio is None or len(portfolio) == 0:
                st.warning("گزارشی در این بازه پیدا نشد.")
            else:
                if hasattr(portfolio, "to_dicts"):
                    portfolio = pd.DataFrame(portfolio.to_dicts())
                elif not isinstance(portfolio, pd.DataFrame):
                    portfolio = pd.DataFrame(portfolio)

                st.success(f"{len(portfolio):,} ردیف دریافت شد.")
                st.dataframe(portfolio, use_container_width=True, hide_index=True)

                st.download_button(
                    "دانلود فایل CSV",
                    portfolio.to_csv(index=False).encode("utf-8-sig"),
                    file_name="fund_portfolio.csv",
                    mime="text/csv"
                )

        except Exception as error:
            st.warning("دریافت گزارش کدال انجام نشد.")
            st.write(str(error))

    st.divider()
    st.subheader("صورت‌های مالی و اطلاعیه‌های کدال")
    codal_kind = st.selectbox(
        "نوع اطلاعات کدال",
        ["صورت سود و زیان", "ترازنامه", "جریان وجوه نقد", "اطلاعیه‌ها", "خلاصه مالی"]
    )

    if st.button("دریافت اطلاعات با Alilnvest-Codal"):
        try:
            import alilnvest_codal as cp

            with st.spinner("در حال دریافت اطلاعات کدال..."):
                if codal_kind == "صورت سود و زیان":
                    result = cp.income_statement(ticker, max_reports=5)
                elif codal_kind == "ترازنامه":
                    result = cp.balance_sheet(ticker, max_reports=5)
                elif codal_kind == "جریان وجوه نقد":
                    result = cp.cash_flow_statement(ticker, max_reports=5)
                elif codal_kind == "اطلاعیه‌ها":
                    result = cp.search_letters(ticker, max_pages=1)
                else:
                    result = cp.financial_snapshot(ticker)

            st.write(result)

        except ModuleNotFoundError:
            st.error("برای نصب این ابزار، دستور زیر را اجرا کنید:")
            st.code("pip install Alilnvest-Codal")
        except Exception as error:
            st.warning("دریافت اطلاعات کدال انجام نشد.")
            st.write(str(error))

st.divider()
st.caption("منابع: فیپیران، وب‌سایت ارائه‌دهنده صندوق و کدال. داده‌های ناموجود صفر یا ساختگی نمی‌شوند.")
st.caption("این داشبورد ابزار پژوهش و نمایش اطلاعات است و توصیه خرید یا فروش نیست.")


# --------------------------------------------------
# تاریخچه قیمت از کتابخانه‌های دیگر
# --------------------------------------------------

with tab4:
    show_other_sources()

    st.divider()
    st.subheader("ابزارهای دیگر Fima")

    if st.button("نمایش دیده‌بان اختیار معامله"):
        try:
            from fima import download_market_watch

            with st.spinner("در حال دریافت دیده‌بان اختیار معامله..."):
                options = download_market_watch(stack="Vertical")

            if options is not None and not options.empty:
                st.dataframe(options, use_container_width=True, hide_index=True)
            else:
                st.info("اطلاعات اختیار معامله در دسترس نیست.")
        except Exception as error:
            st.warning("دریافت اطلاعات اختیار معامله انجام نشد.")
            st.write(str(error))

    st.caption("برای جزئیات نصب منابع اختیاری، فایل SOURCES.md را در مخزن ببینید.")
