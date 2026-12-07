import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="RecallRadar | Automotive Recall Analytics",
                   page_icon="🚗", layout="wide")

NAVY = "#17365D"
BLUE = "#176B87"
TEAL = "#36A3B9"

st.markdown("""
<style>
    .stApp { background: #F5F7FA; }
    h1, h2, h3 { color: #17365D; }
    [data-testid="stMetric"] {
        background: white; padding: 18px; border-radius: 12px;
        border: 1px solid #E3EAF1;
    }
    [data-testid="stMetricLabel"] { color: #52606D; }
    [data-testid="stMetricValue"] { color: #17365D; }
</style>
""", unsafe_allow_html=True)

st.title("🚗 RecallRadar")
st.caption("DATA-DRIVEN ANALYSIS OF AUTOMOTIVE RECALLS AND VEHICLE RELIABILITY TRENDS | SIAM • 2012–2026")

@st.cache_data
def load_data(uploaded_file):
    if uploaded_file is not None:
        data = pd.read_csv(uploaded_file)
    else:
        local = Path(__file__).parent / "siam_recalls.csv"
        if not local.exists():
            return None
        data = pd.read_csv(local)
    data.columns = data.columns.astype(str).str.strip()
    required = ["Record_No", "Manufacturer_Name", "Voluntary_Recall_Date",
                "Target_Recall_Vehicles"]
    missing = [c for c in required if c not in data.columns]
    if missing:
        st.error(f"Dataset is missing required columns: {', '.join(missing)}")
        st.stop()
    data["Voluntary_Recall_Date"] = pd.to_datetime(
        data["Voluntary_Recall_Date"], format="%d-%b-%Y", errors="coerce"
    )
    data["Target_Recall_Vehicles"] = pd.to_numeric(
        data["Target_Recall_Vehicles"], errors="coerce"
    )
    data["Recall_Year"] = data["Voluntary_Recall_Date"].dt.year
    return data

with st.sidebar:
    st.header("Data & Filters")
    uploaded = st.file_uploader("Upload SIAM recall CSV", type=["csv"])
    st.caption("Upload siam_recalls.csv. The app preserves missing values and does not impute them.")

df = load_data(uploaded)
if df is None:
    st.info("Upload your `siam_recalls.csv` file in the left sidebar to open the dashboard.")
    st.stop()

df = df[df["Recall_Year"].between(2012, 2026)].copy()
with st.sidebar:
    years = sorted(df["Recall_Year"].dropna().astype(int).unique().tolist())
    selected_years = st.multiselect("Recall year", years, default=years)
    makers = sorted(df["Manufacturer_Name"].dropna().unique().tolist())
    selected_makers = st.multiselect("Manufacturer", makers, default=makers)

filtered = df[df["Recall_Year"].isin(selected_years) &
              df["Manufacturer_Name"].isin(selected_makers)].copy()

campaigns = len(filtered)
target_total = filtered["Target_Recall_Vehicles"].sum()
manufacturer_count = filtered["Manufacturer_Name"].nunique()
average = filtered["Target_Recall_Vehicles"].mean()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Campaigns", f"{campaigns:,}")
c2.metric("Target Recall Vehicles", f"{target_total:,.0f}")
c3.metric("Manufacturers", f"{manufacturer_count:,}")
c4.metric("Average Vehicles / Campaign", f"{average:,.2f}" if pd.notna(average) else "N/A")

st.divider()
left, right = st.columns(2)
annual = (filtered.dropna(subset=["Recall_Year"])
          .groupby("Recall_Year", as_index=False)
          .agg(Recall_Campaigns=("Record_No", "count"),
               Target_Vehicles=("Target_Recall_Vehicles", "sum")))
with left:
    st.subheader("Annual Recall Campaign Trend")
    if not annual.empty:
        fig = px.bar(annual, x="Recall_Year", y="Recall_Campaigns",
                     labels={"Recall_Year":"Recall Year","Recall_Campaigns":"Campaigns"},
                     color_discrete_sequence=[BLUE])
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No annual data for the selected filters.")
with right:
    st.subheader("Target Recall Vehicles by Year")
    if not annual.empty:
        fig = px.line(annual, x="Recall_Year", y="Target_Vehicles", markers=True,
                      labels={"Recall_Year":"Recall Year","Target_Vehicles":"Target Vehicles"},
                      color_discrete_sequence=[TEAL])
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No annual data for the selected filters.")

st.divider()
left, right = st.columns([1.2, 0.8])
manufacturer = (filtered.groupby("Manufacturer_Name", as_index=False)
                .agg(Recall_Campaigns=("Record_No", "count"),
                     Target_Vehicles=("Target_Recall_Vehicles", "sum"))
                .sort_values("Target_Vehicles", ascending=False))
with left:
    st.subheader("Top 10 Manufacturers by Target Recall Vehicles")
    top10 = manufacturer.head(10).sort_values("Target_Vehicles")
    if not top10.empty:
        fig = px.bar(top10, x="Target_Vehicles", y="Manufacturer_Name",
                     orientation="h",
                     labels={"Target_Vehicles":"Target Recall Vehicles",
                             "Manufacturer_Name":"Manufacturer"},
                     color_discrete_sequence=[BLUE])
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Target Vehicle Distribution")
    vals = filtered["Target_Recall_Vehicles"].dropna()
    if not vals.empty:
        fig = px.histogram(vals, nbins=30, labels={"value":"Target Recall Vehicles"},
                           color_discrete_sequence=[TEAL])
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("Campaign Data")
st.dataframe(filtered.sort_values("Voluntary_Recall_Date", ascending=False),
             use_container_width=True, hide_index=True)

st.download_button("⬇ Download filtered campaign data",
                   data=filtered.to_csv(index=False).encode("utf-8-sig"),
                   file_name="RecallRadar_Filtered_Data.csv",
                   mime="text/csv")

with st.expander("Data quality & interpretation notes"):
    st.write(f"Rows in source dataset: {len(df):,}")
    st.write(f"Fully duplicated rows: {int(df.duplicated().sum()):,}")
    st.write("Missing values are retained; no imputation is performed.")
    st.write("Target recall vehicles represent campaign coverage, not confirmed failures or exposure-adjusted reliability rates.")
    st.write("The 2026 data is partial through 30 September 2026.")
    st.write("The SIAM CSV does not contain a separate vehicle-class field. Defect-text classification, clustering, predictive modelling and formal outlier detection are not implemented.")
