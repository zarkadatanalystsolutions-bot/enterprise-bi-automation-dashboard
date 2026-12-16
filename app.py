from __future__ import annotations

from datetime import date
from io import BytesIO

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Enterprise BI & Delivery Automation Hub",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def generate_dataset(rows: int = 2_000) -> pd.DataFrame:
    """Create a reproducible, realistic sample portfolio for the dashboard."""
    rng = np.random.default_rng(42)
    regions = np.array(["North America", "EMEA", "APAC", "LATAM"])
    tiers = np.array(["Enterprise", "Strategic", "Mid-Market", "SMB"])
    service_lines = np.array(
        [
            "Implementation",
            "Managed Services",
            "Data & Analytics",
            "E-Commerce Enablement",
            "Cloud & Integration",
        ]
    )
    statuses = np.array(["On Time", "At Risk", "Delayed"])

    start = np.datetime64("2024-01-01")
    end = np.datetime64(date.today().isoformat()) + np.timedelta64(1, "D")
    day_count = max(int((end - start) / np.timedelta64(1, "D")), 1)
    dates = start + rng.integers(0, day_count, size=rows).astype("timedelta64[D]")
    client_tier = rng.choice(tiers, size=rows, p=[0.35, 0.18, 0.30, 0.17])
    service_line = rng.choice(
        service_lines, size=rows, p=[0.25, 0.19, 0.22, 0.18, 0.16]
    )
    region = rng.choice(regions, size=rows, p=[0.42, 0.27, 0.19, 0.12])

    tier_multiplier = pd.Series(client_tier).map(
        {"Enterprise": 2.4, "Strategic": 1.8, "Mid-Market": 1.2, "SMB": 0.72}
    ).to_numpy()
    service_multiplier = pd.Series(service_line).map(
        {
            "Implementation": 1.3,
            "Managed Services": 1.0,
            "Data & Analytics": 1.25,
            "E-Commerce Enablement": 1.15,
            "Cloud & Integration": 1.4,
        }
    ).to_numpy()
    revenue = np.maximum(
        rng.lognormal(mean=9.0, sigma=0.55, size=rows)
        * tier_multiplier
        * service_multiplier,
        1_000,
    ).round(2)
    cost = (revenue * rng.uniform(0.52, 0.86, size=rows)).round(2)
    profit = (revenue - cost).round(2)
    delivery_status = rng.choice(statuses, size=rows, p=[0.79, 0.14, 0.07])
    sprint_velocity = rng.normal(loc=42, scale=10, size=rows).clip(12, 75).round(1)
    csat_score = rng.normal(loc=4.25, scale=0.48, size=rows).clip(1, 5).round(1)

    return pd.DataFrame(
        {
            "Date": pd.to_datetime(dates),
            "Region": region,
            "Client_Tier": client_tier,
            "Service_Line": service_line,
            "Revenue": revenue,
            "Cost": cost,
            "Profit": profit,
            "Delivery_Status": delivery_status,
            "Sprint_Velocity": sprint_velocity,
            "CSAT_Score": csat_score,
        }
    )


def build_excel_report(data: pd.DataFrame) -> bytes:
    summary = pd.DataFrame(
        {
            "Metric": [
                "Records",
                "Total Revenue",
                "Net Profit",
                "Net Profit Margin",
                "On-Time Delivery",
                "Average CSAT",
            ],
            "Value": [
                len(data),
                data["Revenue"].sum(),
                data["Profit"].sum(),
                data["Profit"].sum() / data["Revenue"].sum()
                if data["Revenue"].sum()
                else 0,
                (data["Delivery_Status"].eq("On Time").mean() if len(data) else 0),
                data["CSAT_Score"].mean() if len(data) else 0,
            ],
        }
    )
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        data.to_excel(writer, sheet_name="Filtered Portfolio", index=False)
        summary.to_excel(writer, sheet_name="Executive Summary", index=False)
    return output.getvalue()


data = generate_dataset()

st.title("Enterprise BI & Delivery Automation Hub")
st.caption(
    "A unified view of commercial performance, delivery health, and client outcomes."
)

with st.sidebar:
    st.header("Portfolio filters")
    selected_regions = st.multiselect(
        "Region", sorted(data["Region"].unique()), default=sorted(data["Region"].unique())
    )
    selected_tiers = st.multiselect(
        "Client Tier",
        sorted(data["Client_Tier"].unique()),
        default=sorted(data["Client_Tier"].unique()),
    )
    selected_services = st.multiselect(
        "Service Line",
        sorted(data["Service_Line"].unique()),
        default=sorted(data["Service_Line"].unique()),
    )

filtered = data.loc[
    data["Region"].isin(selected_regions)
    & data["Client_Tier"].isin(selected_tiers)
    & data["Service_Line"].isin(selected_services)
].copy()

revenue_total = filtered["Revenue"].sum()
profit_total = filtered["Profit"].sum()
margin = profit_total / revenue_total if revenue_total else 0
on_time_rate = (
    filtered["Delivery_Status"].eq("On Time").mean() if not filtered.empty else 0
)
avg_csat = filtered["CSAT_Score"].mean() if not filtered.empty else 0

kpi_cols = st.columns(4)
kpi_cols[0].metric("Total Revenue", f"${revenue_total:,.0f}")
kpi_cols[1].metric("Net Profit Margin", f"{margin:.1%}")
kpi_cols[2].metric("On-Time Delivery", f"{on_time_rate:.1%}")
kpi_cols[3].metric("Avg CSAT", f"{avg_csat:.2f} / 5" if not filtered.empty else "—")

st.divider()
left_chart, right_chart = st.columns(2)

with left_chart:
    st.subheader("Monthly Revenue Trend")
    if filtered.empty:
        st.info("No records match the selected filters.")
    else:
        monthly = (
            filtered.assign(Month=filtered["Date"].dt.to_period("M").dt.to_timestamp())
            .groupby("Month", as_index=False)["Revenue"]
            .sum()
        )
        fig = px.line(
            monthly,
            x="Month",
            y="Revenue",
            markers=True,
            labels={"Revenue": "Revenue ($)", "Month": ""},
        )
        fig.update_traces(line_color="#2563eb", hovertemplate="%{x|%b %Y}<br>$%{y:,.0f}<extra></extra>")
        fig.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            yaxis_tickprefix="$",
            yaxis_tickformat=",.0f",
        )
        st.plotly_chart(fig, width="stretch")

with right_chart:
    st.subheader("Revenue by Service Line")
    if filtered.empty:
        st.info("No records match the selected filters.")
    else:
        service_revenue = (
            filtered.groupby("Service_Line", as_index=False)["Revenue"]
            .sum()
            .sort_values("Revenue", ascending=False)
        )
        fig = px.bar(
            service_revenue,
            x="Service_Line",
            y="Revenue",
            color="Revenue",
            color_continuous_scale="Blues",
            labels={"Revenue": "Revenue ($)", "Service_Line": ""},
        )
        fig.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
            yaxis_tickprefix="$",
            yaxis_tickformat=",.0f",
        )
        st.plotly_chart(fig, width="stretch")

left_chart, right_chart = st.columns(2)

with left_chart:
    st.subheader("Delivery Health Donut")
    if filtered.empty:
        st.info("No records match the selected filters.")
    else:
        delivery = (
            filtered["Delivery_Status"]
            .value_counts()
            .reindex(["On Time", "At Risk", "Delayed"], fill_value=0)
            .rename_axis("Delivery_Status")
            .reset_index(name="Projects")
        )
        fig = px.pie(
            delivery,
            names="Delivery_Status",
            values="Projects",
            hole=0.58,
            color="Delivery_Status",
            color_discrete_map={
                "On Time": "#16a34a",
                "At Risk": "#f59e0b",
                "Delayed": "#dc2626",
            },
        )
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), legend_title_text="")
        st.plotly_chart(fig, width="stretch")

with right_chart:
    st.subheader("Regional Profit")
    if filtered.empty:
        st.info("No records match the selected filters.")
    else:
        regional_profit = (
            filtered.groupby("Region", as_index=False)["Profit"]
            .sum()
            .sort_values("Profit", ascending=True)
        )
        fig = px.bar(
            regional_profit,
            x="Profit",
            y="Region",
            orientation="h",
            color="Profit",
            color_continuous_scale="Teal",
            labels={"Profit": "Profit ($)", "Region": ""},
        )
        fig.update_layout(
            margin=dict(l=10, r=10, t=10, b=10),
            coloraxis_showscale=False,
            xaxis_tickprefix="$",
            xaxis_tickformat=",.0f",
        )
        st.plotly_chart(fig, width="stretch")

st.subheader("Executive Insights")
if filtered.empty:
    st.info("No portfolio records are available for this filter selection.")
else:
    top_service = filtered.groupby("Service_Line")["Revenue"].sum().idxmax()
    top_region = filtered.groupby("Region")["Profit"].sum().idxmax()
    delayed_rate = filtered["Delivery_Status"].eq("Delayed").mean()
    delivery_readout = (
        f"{on_time_rate:.1%} of engagements are on time, with "
        f"{delayed_rate:.1%} delayed."
    )
    csat_readout = (
        f"Average CSAT is {avg_csat:.2f}/5."
        if avg_csat
        else "CSAT is not available for this selection."
    )
    st.info(
        f"**Commercial performance:** ${revenue_total:,.0f} in revenue at a "
        f"{margin:.1%} net profit margin. **Leading service line:** {top_service}. "
        f"**Regional profit leader:** {top_region}. **Delivery:** {delivery_readout} "
        f"{csat_readout}"
    )

st.download_button(
    label="Download Excel report (.xlsx)",
    data=build_excel_report(filtered),
    file_name="enterprise_bi_delivery_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    disabled=filtered.empty,
)
