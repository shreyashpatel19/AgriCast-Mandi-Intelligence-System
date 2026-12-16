import streamlit as st

def configure_page():
    st.set_page_config(page_title="AgriCast | Mandi Intelligence System",
                       page_icon="🌾", layout="wide")
    st.markdown("""
    <style>
    .block-container {padding-top: 1.8rem; padding-bottom: 3rem;}
    .agricast-header {background:linear-gradient(120deg,#173F2D,#347653);
      padding:28px 32px;border-radius:16px;margin-bottom:22px;}
    .agricast-eyebrow {color:#C8E5D0;font-size:12px;font-weight:650;letter-spacing:2px;text-transform:uppercase;}
    .agricast-title {color:white;font-size:34px;font-weight:750;margin:9px 0 6px;}
    .agricast-subtitle {color:#E1EEE4;font-size:15px;margin:0;}
    section[data-testid="stSidebar"] {background:#EDF3ED;border-right:1px solid #DCE7DC;}
    div[data-testid="stMetric"] {background:white;border:1px solid #E2EAE2;padding:15px;border-radius:12px;}
    div[data-testid="stMetricValue"] {color:#245C43;font-weight:700;}
    </style>""", unsafe_allow_html=True)

def render_header():
    st.markdown("""
    <div class="agricast-header">
      <div class="agricast-eyebrow">Agricultural Market Intelligence</div>
      <div class="agricast-title">🌾 AgriCast</div>
      <p class="agricast-subtitle">Mandi Intelligence System | Madhya Pradesh</p>
      <p style="color:#E1EEE4;font-size:14px;margin:14px 0 0;">
        Understand market prices. Compare mandis. Explore historical selling patterns.
      </p>
    </div>""", unsafe_allow_html=True)

def render_sidebar(data):
    st.sidebar.markdown("## 🌾 AgriCast")
    st.sidebar.caption("MANDI INTELLIGENCE SYSTEM")
    districts = sorted(data["District"].dropna().unique())
    default = districts.index("Jabalpur") if "Jabalpur" in districts else 0
    district = st.sidebar.selectbox("Select district", districts, index=default)
    crops = sorted(data.loc[data["District"].eq(district), "Commodity"].dropna().unique())
    crop = st.sidebar.selectbox("Select crop", crops)
    st.sidebar.divider()
    st.sidebar.markdown("**Wholesale mandi prices**")
    st.sidebar.caption("Prices are in ₹ per quintal. Transportation and market fees are excluded.")
    st.sidebar.caption("Source: Agmarknet · data.gov.in")
    return district, crop

def render_overview(data):
    st.subheader("Market overview")
    a, b, c, d = st.columns(4)
    a.metric("Mandis covered", f"{data['Market'].nunique():,}")
    b.metric("Districts", f"{data['District'].nunique():,}")
    c.metric("Crops", f"{data['Commodity'].nunique():,}")
    bdate = data["Arrival_Date"].max()
    d.metric("Latest data", bdate.strftime("%d %b %Y"))
    st.caption("Historical wholesale market prices · ₹ per quintal")
    st.divider()
