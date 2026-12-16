import plotly.express as px
import streamlit as st

def render_trends_page(weekly, crop, district):
    st.subheader(f"{crop} price trends in {district}")
    subset = weekly[(weekly["Commodity"] == crop) & (weekly["District"] == district)].dropna(subset=["price"])
    if subset.empty:
        st.warning("No weekly price history is available for this selection.")
        return
    a,b,c = st.columns(3)
    a.metric("Average weekly price", f"₹{subset['price'].mean():,.0f}/qtl")
    b.metric("Lowest weekly price", f"₹{subset['price'].min():,.0f}/qtl")
    c.metric("Highest weekly price", f"₹{subset['price'].max():,.0f}/qtl")
    fig = px.line(subset.sort_values("week"), x="week", y="price", markers=True,
                  labels={"week":"Week","price":"Price (₹ per quintal)"},
                  title="Weekly median wholesale price")
    fig.add_vrect(x0="2025-11-01", x1="2025-11-30", fillcolor="grey", opacity=.18,
                  line_width=0, annotation_text="Reporting gap")
    fig.update_traces(line=dict(width=2.5), marker=dict(size=5))
    fig.update_layout(template="plotly_white", height=460, hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The shaded period marks the reporting gap highlighted in the original project analysis.")
