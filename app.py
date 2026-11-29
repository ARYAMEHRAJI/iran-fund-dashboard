import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

st.set_page_config(
    page_title="داشبورد صندوق‌های سرمایه‌گذاری ایران",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700&display=swap');
html, body, [class*="css"], [class*="st-"] {
    font-family: 'Vazirmatn', sans-serif;
}
.block-container { direction: rtl; text-align: right; padding-top: 1.5rem; }
[data-testid="stSidebar"] { direction: rtl; text-align: right; }
[data-testid="stMetric"] { direction: rtl; text-align: right; }
h1, h2, h3, p, label { text-align: right; }
</style>
""", unsafe_allow_html=True)

st.title("📊 داشبورد صندوق‌های سرمایه‌گذاری ایران")
st.caption("نمایش اطلاعات عمومی صندوق‌ها، NAV، ترکیب دارایی و گزارش پرتفوی سهامی")

@st.cache_data(ttl=1800, show_spinner=False)
def load_fund_list():
    from fima import get_all_funds
    return get_all_funds()

@st.cache_data(ttl=1800, show_spinner=False)
def load_nav(fund_name):
    from fima import get_daily_navs
    return get_daily_navs(fund_name)

@st.cache_data(ttl=1800, show_spinner=False)
def load_allocation(fund_name):
    from fima import get_daily_asset_allocation
    return get_daily_asset_allocation(fund_name)

@st.cache_data(ttl=1800, show_spinner=False)
def load_codal_portfolio(ticker, from_date, to_date):
    from codalpy import Codal
    client = Codal(issuer=ticker, from_jdate=from_date, to_jdate=to_date)
    result = client.fund_monthly_portfolio()
    if hasattr(result, "to_dicts"):
        return pd.DataFrame(result.to_dicts())
    if isinstance(result, pd.DataFrame):
        return result
    return pd.DataFrame(result)

def show_error(title, exc):
    st.error(f"{title}: {str(exc)}")
    st.info("ممکن است وب‌سایت ارائه‌دهنده، کدال یا اتصال اینترنت موقتاً در دسترس نباشد. داده ناموجود به‌عنوان صفر نمایش داده نمی‌شود.")

def format_number(value):
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return "—"

with st.sidebar:
    st.header("تنظیمات")
    st.write("اطلاعات صندوق‌ها از فهرست فیپیران و وب‌سایت ارائه‌دهنده دریافت می‌شود.")
    refresh = st.button("🔄 دریافت دوباره اطلاعات", use_container_width=True)
    if refresh:
        st.cache_data.clear()

try:
    with st.spinner("در حال دریافت فهرست صندوق‌ها..."):
        funds = load_fund_list()
except Exception as exc:
    show_error("دریافت فهرست صندوق‌ها ناموفق بود", exc)
    st.stop()

if funds is None or funds.empty:
    st.warning("در حال حاضر فهرست صندوقی از منبع دریافت نشد.")
    st.stop()

funds = funds.copy()
if "FundName" not in funds.columns:
    st.error("ساختار اطلاعات دریافتی با نسخه مورد انتظار برنامه مطابقت ندارد.")
    st.write("ستون‌های دریافت‌شده:", list(funds.columns))
    st.stop()

col_a, col_b, col_c = st.columns(3)
col_a.metric("تعداد ردیف‌های فهرست", f"{len(funds):,}")
col_b.metric("تعداد نام‌های یکتا", f"{funds['FundName'].nunique():,}")
if "FundTypeName" in funds.columns:
    col_c.metric("گروه‌های صندوق", f"{funds['FundTypeName'].nunique():,}")
else:
    col_c.metric("منبع داده", "فیپیران")

st.divider()

left, right = st.columns([1, 2])
with left:
    search_text = st.text_input("جست‌وجوی نام صندوق", placeholder="مثلاً اهرم، زروان، یاس...")
with right:
    if "FundTypeName" in funds.columns:
        types = ["همه گروه‌ها"] + sorted(funds["FundTypeName"].dropna().astype(str).unique().tolist())
        selected_type = st.selectbox("گروه صندوق", types)
    else:
        selected_type = "همه گروه‌ها"

filtered = funds.copy()
if search_text.strip():
    filtered = filtered[filtered["FundName"].astype(str).str.contains(search_text.strip(), case=False, na=False)]
if selected_type != "همه گروه‌ها" and "FundTypeName" in filtered.columns:
    filtered = filtered[filtered["FundTypeName"].astype(str) == selected_type]

st.subheader("فهرست صندوق‌ها")
display_columns = [c for c in ["FundName", "FundTypeName", "TotalNAV", "WebsiteAddress"] if c in filtered.columns]
st.dataframe(filtered[display_columns], use_container_width=True, hide_index=True)
st.caption("منبع فهرست: فیپیران. وجود نام صندوق در این فهرست به معنی در دسترس بودن تاریخچه NAV یا ترکیب دارایی آن نیست.")

if filtered.empty:
    st.warning("صندوقی با این مشخصات پیدا نشد.")
    st.stop()

fund_names = filtered["FundName"].dropna().astype(str).drop_duplicates().tolist()
default_index = fund_names.index("اهرم") if "اهرم" in fund_names else 0
selected_fund = st.selectbox("صندوق مورد بررسی را انتخاب کنید", fund_names, index=default_index)

st.divider()
st.header(f"بررسی صندوق: {selected_fund}")
tab_info, tab_nav, tab_assets, tab_codal = st.tabs([
    "اطلاعات پایه", "تاریخچه NAV", "ترکیب دارایی", "پرتفوی سهامی کدال"
])

with tab_info:
    row = filtered.loc[filtered["FundName"].astype(str) == selected_fund].iloc[0]
    info_cols = st.columns(3)
    if "FundTypeName" in row.index:
        info_cols[0].metric("نوع صندوق", str(row["FundTypeName"]))
    if "TotalNAV" in row.index and pd.notna(row["TotalNAV"]):
        info_cols[1].metric("ارزش کل دارایی (طبق منبع)", format_number(row["TotalNAV"]))
    if "WebsiteAddress" in row.index and pd.notna(row["WebsiteAddress"]):
        info_cols[2].write("**وب‌سایت ارائه‌دهنده**")
        info_cols[2].write(str(row["WebsiteAddress"]))
    st.write("**مشخصات ثبت‌شده در منبع**")
    st.json({str(k): (None if pd.isna(v) else str(v)) for k, v in row.items()})

with tab_nav:
    st.write("تاریخچه ارزش خالص دارایی‌ها از وب‌سایت ارائه‌دهنده صندوق دریافت می‌شود.")
    try:
        with st.spinner("در حال دریافت تاریخچه NAV..."):
            nav = load_nav(selected_fund)
        if nav is None or nav.empty:
            st.warning("تاریخچه NAV برای این صندوق از منبع دریافت نشد.")
        else:
            nav = nav.copy()
            st.dataframe(nav, use_container_width=True, hide_index=True)
            numeric_candidates = [
                c for c in nav.columns
                if c != "JalaliDate" and pd.api.types.is_numeric_dtype(nav[c])
            ]
            if numeric_candidates:
                date_col = "JalaliDate" if "JalaliDate" in nav.columns else None
                chart_data = nav.copy()
                if date_col:
                    chart_data = chart_data.sort_values(date_col)
                    fig = px.line(chart_data, x=date_col, y=numeric_candidates,
                                  title="روند مقادیر NAV", markers=False)
                    fig.update_layout(legend_title_text="شاخص")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("ستون تاریخ استاندارد در داده وجود ندارد؛ جدول خام نمایش داده شد.")
            else:
                st.info("ستون عددی قابل رسم در خروجی این صندوق پیدا نشد.")
            st.caption("واحد و نوع NAV ممکن است بین صندوق‌ها متفاوت باشد؛ پیش از مقایسه، ستون‌های عادی و ممتاز و واحدهای گزارش را بررسی کنید.")
    except Exception as exc:
        show_error("دریافت NAV ناموفق بود", exc)

with tab_assets:
    st.write("ترکیب دارایی بر اساس آخرین داده‌های منتشرشده توسط وب‌سایت ارائه‌دهنده نمایش داده می‌شود.")
    try:
        with st.spinner("در حال دریافت ترکیب دارایی..."):
            allocation = load_allocation(selected_fund)
        if allocation is None or allocation.empty:
            st.warning("ترکیب دارایی برای این صندوق از منبع دریافت نشد.")
        else:
            allocation = allocation.copy()
            st.dataframe(allocation, use_container_width=True, hide_index=True)
            weight_cols = [c for c in allocation.columns if c.lower() == "weight"]
            if weight_cols:
                weight_col = weight_cols[0]
                label_candidates = [c for c in ["AssetName", "AssetType", "Name", "Title", "Asset"] if c in allocation.columns]
                label_col = label_candidates[0] if label_candidates else allocation.columns[0]
                chart_data = allocation.copy()
                chart_data[weight_col] = pd.to_numeric(chart_data[weight_col], errors="coerce")
                chart_data = chart_data.dropna(subset=[weight_col]).sort_values(weight_col, ascending=False).head(20)
                if not chart_data.empty:
                    fig = px.bar(chart_data, x=weight_col, y=label_col, orientation="h",
                                 title="وزن گروه‌های دارایی (درصد)", text=weight_col)
                    fig.update_layout(yaxis={"categoryorder": "total ascending"})
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("ستون Weight در خروجی این ارائه‌دهنده وجود ندارد؛ جدول خام برای بررسی نمایش داده شده است.")
            st.caption("در این منبع، وزن دارایی در صورت وجود ستون Weight بر حسب درصد گزارش می‌شود. داده مفقود با صفر جایگزین نشده است.")
    except Exception as exc:
        show_error("دریافت ترکیب دارایی ناموفق بود", exc)

with tab_codal:
    st.write("این بخش برای دریافت گزارش ماهانه پرتفوی سهامی صندوق‌های ETF از کدال است؛ برای همه انواع صندوق‌ها کاربرد ندارد.")
    st.warning("در نسخه اول، نماد/نام ناشر را وارد کنید. نمونه پیش‌فرض «اهرم» است. اطلاعات این بخش از گزارش‌های کدال می‌آید، نه از فهرست فیپیران.")
    ticker = st.text_input("نماد یا نام ناشر در کدال", value="اهرم")
    date_col1, date_col2 = st.columns(2)
    with date_col1:
        from_date = st.text_input("از تاریخ شمسی (YYYY-MM-DD)", value="1405-01-01")
    with date_col2:
        to_date = st.text_input("تا تاریخ شمسی (YYYY-MM-DD)", value="1405-09-08")
    if st.button("دریافت پرتفوی از کدال", type="primary"):
        if not ticker.strip():
            st.warning("ابتدا نماد یا نام ناشر را وارد کنید.")
        else:
            try:
                with st.spinner("در حال دریافت گزارش‌های کدال..."):
                    portfolio = load_codal_portfolio(ticker.strip(), from_date.strip(), to_date.strip())
                if portfolio.empty:
                    st.warning("گزارشی در بازه انتخاب‌شده دریافت نشد.")
                else:
                    st.success(f"{len(portfolio):,} ردیف از گزارش‌های پرتفوی دریافت شد.")
                    st.dataframe(portfolio, use_container_width=True, hide_index=True)
                    csv = portfolio.to_csv(index=False).encode("utf-8-sig")
                    st.download_button("دانلود خروجی CSV", data=csv,
                                       file_name=f"{ticker.strip()}_portfolio.csv",
                                       mime="text/csv")
                    if "name" in portfolio.columns:
                        st.subheader("اقلام گزارش‌شده")
                        st.write(f"تعداد دارایی‌های ثبت‌شده: {portfolio['name'].nunique():,}")
            except Exception as exc:
                show_error("دریافت گزارش کدال ناموفق بود", exc)

st.divider()
st.caption("این داشبورد ابزار مشاهده و تحلیل داده است و توصیه خرید یا فروش محسوب نمی‌شود. صحت و تازگی داده‌ها به منابع اصلی و دسترسی اینترنت وابسته است.")
