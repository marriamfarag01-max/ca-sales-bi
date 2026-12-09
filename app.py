"""Canada Sales - Executive BI Dashboard (BIDM Assignment 3)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Canada Sales BI", page_icon="🍁", layout="wide")

DATA = Path(__file__).parent / "data" / "ca_sales_clean.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["Date"])
    df["Month"] = df["Date"].dt.to_period("M").dt.to_timestamp()
    df["Year"] = df["Date"].dt.year
    return df


def money(x: float) -> str:
    return f"${x/1e6:,.2f}M" if abs(x) >= 1e6 else f"${x/1e3:,.1f}K"


def pct_delta(cur: float, prev: float):
    return None if prev == 0 else f"{(cur - prev) / prev * 100:+.1f}%"


df = load_data()

# ---------------- Sidebar filters (OLAP slice / dice) ----------------
st.sidebar.header("🔎 Filters")
dmin, dmax = df["Date"].min().date(), df["Date"].max().date()
default_start = max(dmin, (pd.Timestamp(dmax) - pd.DateOffset(years=3)).date())
date_range = st.sidebar.date_input("Date range", (default_start, dmax), min_value=dmin, max_value=dmax)
provinces = st.sidebar.multiselect("Province", sorted(df["Province"].unique()), default=sorted(df["Province"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()), default=sorted(df["Category"].unique()))
segments = st.sidebar.multiselect("Segment", sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique()))
mfrs = st.sidebar.multiselect("Manufacturer", sorted(df["Manufacturer"].unique()), default=sorted(df["Manufacturer"].unique()))

if not (isinstance(date_range, tuple) and len(date_range) == 2):
    st.info("Pick both a start and an end date to continue.")
    st.stop()
start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

mask = (
    df["Date"].between(start, end)
    & df["Province"].isin(provinces)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
    & df["Manufacturer"].isin(mfrs)
)
f = df[mask]

st.title("🍁 Canada Sales — Executive BI Dashboard")
st.caption(f"{start:%b %d, %Y} → {end:%b %d, %Y}  •  {len(f):,} transactions after filters")

# Empty-state handling
if f.empty:
    st.warning("No data matches the current filters. Widen the date range or select more values.")
    st.stop()

# ---------------- Previous period (same length, directly before) ----------------
span = end - start
prev_start, prev_end = start - span - pd.Timedelta(days=1), start - pd.Timedelta(days=1)
pmask = (
    df["Date"].between(prev_start, prev_end)
    & df["Province"].isin(provinces)
    & df["Category"].isin(categories)
    & df["Segment"].isin(segments)
    & df["Manufacturer"].isin(mfrs)
)
p = df[pmask]

# ---------------- KPI cards ----------------
rev, units, n = f["Revenue"].sum(), f["Units"].sum(), len(f)
prev_rev, prev_units, prev_n = p["Revenue"].sum(), p["Units"].sum(), len(p)
aov = rev / n
prev_aov = prev_rev / prev_n if prev_n else 0
top_mfr = f.groupby("Manufacturer")["Revenue"].sum().sort_values(ascending=False)
top_share = top_mfr.iloc[0] / rev * 100

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", money(rev), pct_delta(rev, prev_rev))
c2.metric("Units Sold", f"{units:,}", pct_delta(units, prev_units))
c3.metric("Transactions", f"{n:,}", pct_delta(n, prev_n))
c4.metric("Avg Revenue / Transaction", f"${aov:,.0f}", pct_delta(aov, prev_aov))
c5.metric("Top Manufacturer Share", f"{top_share:.1f}%", f"{top_mfr.index[0]}", delta_color="off")
st.caption("Deltas compare with the previous period of equal length (shown only if data exists).")

# ---------------- Tabs ----------------
t1, t2, t3, t4 = st.tabs(["📈 Trend", "📊 Comparison", "🔬 Drill-down", "🏆 Scorecard & Data"])

with t1:
    monthly = f.groupby("Month").agg(Revenue=("Revenue", "sum"), Units=("Units", "sum")).reset_index()
    monthly["MA_6"] = monthly["Revenue"].rolling(6, min_periods=1).mean()
    fig = go.Figure()
    fig.add_bar(x=monthly["Month"], y=monthly["Units"], name="Units", yaxis="y2", opacity=0.35)
    fig.add_scatter(x=monthly["Month"], y=monthly["Revenue"], name="Revenue", mode="lines", line=dict(width=2))
    fig.add_scatter(x=monthly["Month"], y=monthly["MA_6"], name="6-mo avg", mode="lines", line=dict(dash="dash"))
    fig.update_layout(
        title="Monthly Revenue & Units (dual axis)", hovermode="x unified", height=450,
        yaxis=dict(title="Revenue ($)"), yaxis2=dict(title="Units", overlaying="y", side="right", showgrid=False),
        legend=dict(orientation="h", y=-0.2),
    )
    st.plotly_chart(fig, width="stretch")

    yearly = f.groupby("Year")["Revenue"].sum().reset_index()
    st.plotly_chart(px.bar(yearly, x="Year", y="Revenue", title="Revenue by Year", text_auto=".2s"), width="stretch")

with t2:
    a, b = st.columns(2)
    prov = f.groupby("Province")["Revenue"].sum().reset_index().sort_values("Revenue")
    a.plotly_chart(px.bar(prov, x="Revenue", y="Province", orientation="h", title="Revenue by Province", text_auto=".2s"), width="stretch")
    mf = top_mfr.head(10).reset_index().sort_values("Revenue")
    b.plotly_chart(px.bar(mf, x="Revenue", y="Manufacturer", orientation="h", title="Top 10 Manufacturers", text_auto=".2s"), width="stretch")
    heat = f.pivot_table(values="Revenue", index="Province", columns="Category", aggfunc="sum", fill_value=0)
    st.plotly_chart(px.imshow(heat, text_auto=".2s", aspect="auto", color_continuous_scale="Oranges", title="Province × Category Revenue Cube (heatmap)"), width="stretch")

with t3:
    sb = f.groupby(["Province", "Category", "Segment"])["Revenue"].sum().reset_index()
    st.plotly_chart(px.sunburst(sb, path=["Province", "Category", "Segment"], values="Revenue", title="Drill-down: Province → Category → Segment", height=550), width="stretch")
    prod = f.groupby(["Manufacturer", "Product"]).agg(Units=("Units", "sum"), Revenue=("Revenue", "sum")).reset_index()
    prod["Price_per_Unit"] = prod["Revenue"] / prod["Units"]
    sc = px.scatter(prod, x="Units", y="Revenue", size="Price_per_Unit", color="Manufacturer", hover_name="Product",
                    log_x=True, log_y=True, title="Relationship: Units vs Revenue per Product (bubble = unit price)", height=520)
    st.plotly_chart(sc, width="stretch")

with t4:
    sc_df = f.groupby("Province").agg(Revenue=("Revenue", "sum"), Units=("Units", "sum"), Transactions=("Revenue", "size")).reset_index()
    sc_df["Share_%"] = sc_df["Revenue"] / rev * 100
    trend = f.groupby(["Province", "Month"])["Revenue"].sum().reset_index()
    sc_df["Last_12_Months"] = sc_df["Province"].map(lambda x: trend[trend.Province == x].sort_values("Month")["Revenue"].tail(12).tolist())
    st.dataframe(
        sc_df.sort_values("Revenue", ascending=False), width="stretch", hide_index=True,
        column_config={
            "Revenue": st.column_config.ProgressColumn("Revenue ($)", format="$%.0f", min_value=0, max_value=float(sc_df["Revenue"].max())),
            "Share_%": st.column_config.NumberColumn("Share", format="%.1f%%"),
            "Last_12_Months": st.column_config.LineChartColumn("12-Mo Trend"),
        },
    )
    st.download_button("⬇️ Download filtered data (CSV)", f.drop(columns=["Month", "Year"]).to_csv(index=False).encode(),
                       file_name="ca_sales_filtered.csv", mime="text/csv")

# ---------------- Automated insights ----------------
st.subheader("💡 Automated Insights")
prov_rev = f.groupby("Province")["Revenue"].sum().sort_values(ascending=False)
st.success(f"🏆 **Top performer:** {prov_rev.index[0]} leads with {money(prov_rev.iloc[0])} ({prov_rev.iloc[0] / rev * 100:.1f}% of revenue).")
if prev_rev:
    chg = (rev - prev_rev) / prev_rev * 100
    (st.error if chg < -10 else st.info)(f"{'⚠️ **Action needed:**' if chg < -10 else '📌'} Revenue is {chg:+.1f}% vs the previous equal-length period.")
else:
    st.info("📌 No earlier period available for comparison with these filters.")
if top_share > 50:
    st.warning(f"⚠️ **Concentration risk:** {top_mfr.index[0]} accounts for {top_share:.1f}% of revenue.")
