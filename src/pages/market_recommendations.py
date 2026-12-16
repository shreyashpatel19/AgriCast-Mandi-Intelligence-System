import pandas as pd
import plotly.express as px
import streamlit as st
from src.recommendations import compare_mandis


def render_market_page(data, crop, district):
    st.subheader(f"Compare historical mandi performance for {crop}")
    st.caption(
        "Compare observed prices, price dispersion and reporting coverage. "
        "A higher historical price does not by itself establish higher farmer profit."
    )
    left, right = st.columns(2)
    scope = left.radio("Market coverage", [f"{district} only", "Whole region"], horizontal=True)
    days = right.select_slider("Analysis period", [30, 60, 90, 120, 150, 180], value=90,
                               format_func=lambda n: f"Last {n} days")
    result = compare_mandis(
        crop, [district] if scope.endswith("only") else None,
        window_days=days, min_reports=10, min_active_weeks=3,
        top_n=15, data=data,
    )
    if result.empty:
        st.warning("Insufficient recent observations. Try the whole region or a longer analysis period.")
        return

    highest = result.iloc[0]
    a, b, c = st.columns(3)
    a.metric("Highest observed median", f"₹{highest['Median_Price']:,.0f}/qtl")
    b.metric("Markets compared", f"{len(result):,}")
    c.metric("Latest observation", pd.to_datetime(result["Latest_Report"]).max().strftime("%d %b %Y"))

    st.markdown("### Historical market comparison")
    display = result.rename(columns={
        "Median_Price_Rank": "Median-price rank",
        "Market": "Mandi",
        "Median_Price": "Median price (₹/qtl)",
        "Mean_Price": "Mean price (₹/qtl)",
        "Vs_Comparable_Market_Median_%": "Vs comparison median (%)",
        "Price_Volatility_CV_%": "Price volatility CV (%)",
        "Price_IQR": "Price IQR (₹/qtl)",
        "Reports": "Reports",
        "Active_Days": "Active days",
        "Active_Weeks": "Active weeks",
        "Latest_Report": "Latest report",
        "Days_Since_Last_Report": "Days since report",
        "Coverage_Status": "Sample coverage",
    })
    st.dataframe(display, use_container_width=True, hide_index=True)

    st.markdown("### Median price comparison")
    chart = px.bar(
        result.sort_values("Median_Price"), x="Median_Price", y="Market",
        color="District", orientation="h", text="Median_Price",
        labels={"Median_Price": "Median modal price (₹/quintal)", "Market": "Mandi"},
        color_discrete_sequence=["#14532D", "#166534", "#15803D", "#16A34A", "#22C55E"],
    )
    chart.update_traces(texttemplate="₹%{text:,.0f}", textposition="outside", cliponaxis=False)
    chart.update_layout(template="plotly_white", height=max(430, len(result) * 34),
                        margin=dict(l=10, r=65, t=35, b=25))
    st.plotly_chart(chart, use_container_width=True)

    with st.expander("How should these comparisons be interpreted?"):
        st.markdown("""
        - **Median modal price:** typical observed modal price; less sensitive to extreme observations than the mean.
        - **Price volatility (CV):** standard deviation divided by mean price, expressed as a percentage. Lower values indicate less variation in the observed sample.
        - **Price IQR:** middle 50% spread of observed prices.
        - **Reports / active weeks:** amount and spread of available evidence; more observations do not guarantee better prices.
        - **Sample coverage:** a descriptive flag based on the number of observations, not a statistical confidence guarantee.

        Markets are ordered by historical median price only. AgriCast does not calculate net profit, account for transport or market fees, or guarantee a future selling outcome. Compare price, volatility, recency and coverage together before making a decision.
        """)
    st.info("This is a historical market-comparison tool, not an individualised selling recommendation.")
