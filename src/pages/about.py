import streamlit as st

def render_about_page(data):
    st.subheader("About AgriCast")
    st.markdown("""
    **AgriCast: Mandi Intelligence System** explores historical agricultural wholesale prices
    to help compare mandi performance, understand seasonal patterns and examine experimental
    short-horizon forecasts.

    **Data source:** Agmarknet via data.gov.in. Prices are expressed in rupees per quintal.

    **How to interpret the analysis**
    - Market comparisons are ordered by historical median modal price and display price
      dispersion, observation coverage and recency. They are not a net-profit ranking.
    - Transportation and market fees are not included; quality, quantity and individual
      selling constraints are not modelled.
    - Forecasts are experimental. A crop is labelled trusted only when the selected model
      beats a persistence baseline on MAE in both configured time-ordered backtests.
    - Missing or irregular market reports can affect comparisons and model performance.
    """)
    st.markdown("### Dataset currently loaded")
    a,b,c = st.columns(3)
    a.metric("Records", f"{len(data):,}")
    b.metric("First observation", data["Arrival_Date"].min().strftime("%d %b %Y"))
    c.metric("Last observation", data["Arrival_Date"].max().strftime("%d %b %Y"))
    st.caption("Crop and district coverage is derived from the cleaned dataset, not a hardcoded dashboard list.")
