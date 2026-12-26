import os

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CSV_PATH = os.path.join(DATA_DIR, "space_launch_tracker.csv")

# same colours on every chart
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = ["#e8590c", "#4dabf7", "#94d82d", "#fcc419", "#da77f2"]

st.set_page_config(page_title="Space Launch Tracker", layout="wide")
st.title("Space Launch Tracker")
st.caption("Past rocket launches pulled from the Launch Library 2 API")

if not os.path.exists(CSV_PATH):
    st.error("No CSV found. Run pipeline.py first.")
    st.stop()


@st.cache_data
def load_data():
    df = pd.read_csv(CSV_PATH)  # the file made by pipeline.py
    df["net"] = pd.to_datetime(df["net"], utc=True)
    df["year"] = df["net"].dt.year
    df["agency_type"] = df["agency_type"].fillna("Unknown")
    df["success"] = df["status"].str.contains("Success", case=False, na=False)
    df["failed"] = df["status"].str.contains("fail", case=False, na=False)
    return df


df = load_data()
if df.empty:
    st.warning("CSV is empty. Run pipeline.py first.")
    st.stop()

# filters
st.sidebar.title("Filters")
lo, hi = int(df["year"].min()), int(df["year"].max())
years = st.sidebar.slider("Years", lo, hi, (lo, hi)) if lo < hi else (lo, hi)
types = sorted(df["agency_type"].unique())
picked = st.sidebar.multiselect("Agency type", types, default=types)

data = df[df["year"].between(*years) & df["agency_type"].isin(picked)]
if data.empty:
    st.warning("Nothing matches these filters.")
    st.stop()

# numbers at the top
a, b, c, d = st.columns(4)
a.metric("Launches", len(data))
b.metric("Success rate", f"{data['success'].mean() * 100:.1f}%")
c.metric("Agencies", data["agency"].nunique())
d.metric("Failed", int(data["failed"].sum()))

# agency success table, used in the findings and in the chart below
rates = data.groupby("agency")["success"].agg(["mean", "count"])
rates = rates[rates["count"] >= 5].sort_values("mean", ascending=False)

st.subheader("What the data shows")
busiest = data["year"].value_counts().idxmax()
st.write(f"- Busiest year in this selection: **{busiest}** ({(data['year'] == busiest).sum()} launches)")
st.write(f"- Most active agency: **{data['agency'].value_counts().idxmax()}**")
if not rates.empty:
    st.write(f"- Best success rate (5+ launches): **{rates.index[0]}** at {rates['mean'].iloc[0] * 100:.0f}%")

tab_a, tab_b, tab_c, tab_d = st.tabs(["Agencies", "Over time", "Failures", "Summary"])

with tab_a:
    st.write("**Q1. Which agencies launch the most?** (top 15)")
    top = data["agency"].value_counts().head(15).rename_axis("agency").reset_index(name="launches")
    st.plotly_chart(px.bar(top, x="agency", y="launches"))

    st.write("Success rate per agency (agencies with at least 5 launches)")
    if rates.empty:
        st.info("No agency has 5 launches with these filters.")
    else:
        r = rates.head(15).reset_index()
        fig = px.bar(r, x="agency", y="mean", hover_data=["count"],
                     labels={"mean": "success rate"})
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig)

with tab_b:
    st.write("**Q2. Are commercial launches growing?**")
    t = data.groupby(["year", "agency_type"]).size().reset_index(name="launches")
    st.plotly_chart(px.line(t, x="year", y="launches", color="agency_type", markers=True))

    st.write("Share of launches that succeeded each year")
    y = data.groupby("year")["success"].mean().reset_index()
    fig2 = px.line(y, x="year", y="success", markers=True)
    fig2.update_yaxes(tickformat=".0%")
    st.plotly_chart(fig2)

with tab_c:
    st.write("**Q3. Why do launches fail?**")
    failed = data[data["failed"]]

    if failed.empty:
        st.info("No failed launches in this selection.")
    else:
        left, right = st.columns(2)

        with left:
            st.write("Failures per year")
            fy = failed.groupby("year").size().reset_index(name="failures")
            st.plotly_chart(px.bar(fy, x="year", y="failures"))

        with right:
            st.write("Agencies with the most failures (top 10)")
            fa = failed["agency"].value_counts().head(10).rename_axis("agency").reset_index(name="failures")
            st.plotly_chart(px.bar(fa, x="failures", y="agency", orientation="h"))

        st.write("Failure rate per year")
        rate = data.groupby("year")["failed"].mean().reset_index()
        fig3 = px.line(rate, x="year", y="failed", markers=True, labels={"failed": "failure rate"})
        fig3.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig3)

        st.write("Failure reasons")
        reasons = failed[failed["fail_reason"].notna() & (failed["fail_reason"] != "")]
        if reasons.empty:
            st.info("No failure reasons recorded for this selection.")
        else:
            st.dataframe(reasons[["name", "agency", "net", "fail_reason"]], hide_index=True)

with tab_d:
    summary = (
        data.groupby("agency")
        .agg(
            launches=("id", "count"),
            successes=("success", "sum"),
            failures=("failed", "sum"),
            first_year=("year", "min"),
            last_year=("year", "max"),
        )
        .reset_index()
    )
    summary["success_rate"] = (summary["successes"] / summary["launches"] * 100).round(1)
    summary = summary.sort_values("launches", ascending=False)

    st.write("Summary by agency")
    st.dataframe(
        summary,
        hide_index=True,
        column_config={
            "success_rate": st.column_config.ProgressColumn(
                "success rate (%)", min_value=0, max_value=100, format="%.1f"
            )
        },
    )

# download the filtered rows; the pipeline CSV is not overwritten
st.download_button("Download CSV", data.to_csv(index=False), "filtered_launches.csv", "text/csv")