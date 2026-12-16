import streamlit as st
from src.data_loader import load_dashboard_data
from src.ui import configure_page, render_header, render_sidebar, render_overview
from src.pages.market_recommendations import render_market_page
from src.pages.seasonal_analysis import render_seasonal_page
from src.pages.price_trends import render_trends_page
from src.pages.forecast_lab import render_forecast_page
from src.pages.about import render_about_page

configure_page()
data, weekly = load_dashboard_data()
if data.empty:
    st.error("No usable AgriCast data found. Build the dataset first; see README.md.")
    st.stop()

render_header()
district, crop = render_sidebar(data)
render_overview(data)

tabs = st.tabs(["Where to sell", "When to sell", "Price trend", "Forecast lab", "About AgriCast"])
with tabs[0]:
    render_market_page(data, crop, district)
with tabs[1]:
    render_seasonal_page(data, weekly, crop, district)
with tabs[2]:
    render_trends_page(weekly, crop, district)
with tabs[3]:
    render_forecast_page(crop, district)
with tabs[4]:
    render_about_page(data)
