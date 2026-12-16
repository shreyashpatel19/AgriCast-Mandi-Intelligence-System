import pandas as pd
import plotly.express as px
import streamlit as st
from src.analysis import seasonal_index, historical_four_week_changes

def render_seasonal_page(data, weekly, crop, district):
    st.subheader(f"When does {crop} usually sell best?")
    st.caption("Explore historical seasonal patterns and past four-week price movements.")
    st.markdown("### Seasonal price pattern")
    st.caption("Index 100 represents that year's average price.")
    index, years = seasonal_index(data, crop)
    if index.notna().sum() < 6:
        st.info("Not enough full-year observations for a reliable seasonal view.")
    else:
        high, low = index.idxmax(), index.idxmin()
        a,b,c = st.columns(3)
        a.metric("Historical high month", pd.Timestamp(2000, high, 1).strftime("%B"))
        b.metric("Historical low month", pd.Timestamp(2000, low, 1).strftime("%B"))
        c.metric("Years analysed", years)
        frame = index.rename("Price index").reset_index()
        frame.columns = ["Month", "Price index"]
        frame["Month name"] = frame["Month"].map(lambda m: pd.Timestamp(2000,int(m),1).strftime("%b"))
        fig = px.line(frame, x="Month name", y="Price index", markers=True)
        fig.add_hline(y=100, line_dash="dash", line_color="#84918A")
        fig.update_layout(template="plotly_white", height=390, yaxis_title="Index (100 = annual average)")
        st.plotly_chart(fig, use_container_width=True)
        st.info(f"{pd.Timestamp(2000, high, 1):%B} had the highest historical index; "
                f"{pd.Timestamp(2000, low, 1):%B} had the lowest.")
    st.divider()
    st.markdown("### What happened in past years?")
    month = st.selectbox("Select starting month", range(1,13),
                         index=pd.Timestamp.today().month-1,
                         format_func=lambda m: pd.Timestamp(2000,m,1).strftime("%B"))
    by_year = historical_four_week_changes(weekly, crop, district, month)
    if len(by_year) < 3:
        st.info("Fewer than three past years have enough observations for this month and district.")
    else:
        a,b,c = st.columns(3)
        a.metric("Years with price increase", f"{int((by_year['change']>0).sum())} of {len(by_year)}")
        b.metric("Typical four-week change", f"{by_year['change'].median():+.1f}%")
        c.metric("Years compared", len(by_year))
        chart = px.bar(by_year.reset_index(), x="Year", y="change", text="change",
                       labels={"change":"Price change (%)"})
        chart.add_hline(y=0, line_dash="dash", line_color="#84918A")
        chart.update_traces(texttemplate="%{text:+.1f}%", textposition="outside")
        chart.update_layout(template="plotly_white", height=360)
        st.plotly_chart(chart, use_container_width=True)
    st.warning("Historical patterns are not predictions or guarantees. Actual prices may differ.")
