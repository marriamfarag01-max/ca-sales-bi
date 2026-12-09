# 🍁 Canada Sales — Executive BI Dashboard

Interactive Streamlit + Plotly dashboard for Canadian sales transactions (1999–2015), built for **BIDM Assignment 3**.

**🔗 Live app:** **🔗 Live app:** https://ca-sales-bi-ntdhguuytclhptspfwb3sv.streamlit.app/

![Dashboard screenshot](screenshots/dashboard.jpg)

![Drill-down](screenshots/drilldown.jpg)

![Comparison](screenshots/comparison.jpg)

## Features
- **4 sidebar filters** (date range, province, category, segment, manufacturer) with empty-state handling
- **5 KPI cards** with deltas vs the previous equal-length period
- **Plotly visuals:** dual-axis monthly trend, province/manufacturer comparison, Province × Category heatmap (OLAP cube), Province → Category → Segment sunburst drill-down, Units vs Revenue bubble scatter
- **Scorecard** with progress bars and sparklines
- **Automated insight callouts** and **filtered CSV download**
- Cached data loading (`@st.cache_data`), relative paths, custom dark theme

## Data
`data/ca_sales_clean.csv` — 75,316 transactions (source: CA_Sales.xlsx). Cleaning: removed 2 rows with non-positive revenue, dropped constant/redundant columns (`Country`, `CountryZip`, `ProductID`), renamed `Zip` → `PostalPrefix`.

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1      # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Key insights
- Total revenue is **$34.1M**; Ontario (31.9%) and Alberta (28.8%) generate ~61% of it, while Quebec contributes only 2.5%.
- **VanArsdel** alone holds 41.5% of revenue (Natura 19.2%, Aliqui 11.4%) — a concentration risk.
- Revenue peaked in 2006 (~$3.0M) and fell ~45% by 2009 (~$1.6M), then stayed flat around $1.6M/year.
- Urban products drive 83.6% of revenue; Convenience (34.9%) and Moderation (31.1%) are the top segments.

## Business recommendations
1. **Grow Quebec:** it is the weakest province (2.5% share) — pilot localized marketing and distribution there.
2. **Reduce dependence on VanArsdel:** invest in the #2/#3 brands (Natura, Aliqui) and diversify the portfolio.
3. **Recover post-2008 volume:** target Urban Convenience/Moderation lines with promotions, since revenue has plateaued at about 55% of its 2006 peak.

## Tech stack
Python · Streamlit · Plotly · Pandas
