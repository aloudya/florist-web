"""Gaya tampilan bersama: hanya tipografi, spasi, dan garis. Warna ikut tema Streamlit."""
import streamlit as st

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Karla:wght@400;500;700&display=swap');
html, body, .stApp, .stApp p, .stApp label, input, textarea, button {font-family:'Karla','Segoe UI',sans-serif}
.stApp h1, .stApp h2, .stApp h3 {font-family:'Cormorant Garamond',Georgia,serif;font-weight:600;line-height:1.15}
.stApp h1 {font-size:3.1rem;letter-spacing:-.015em;margin-bottom:.6rem}
.stApp h2 {font-size:2rem;padding-top:2rem}
.stApp h3 {font-size:1.5rem;padding-top:1.4rem}
.stApp p {line-height:1.65}
[data-testid="stWidgetLabel"] p {font-size:.82rem;font-weight:700;letter-spacing:.02em}
[data-testid="stMainBlockContainer"] {max-width:74rem;padding:5rem clamp(1.2rem,5vw,4.5rem) 6rem}
[data-testid="stMetric"], table, .stApp p, input {font-variant-numeric:tabular-nums}
[data-testid="stMetricValue"] {font-family:'Cormorant Garamond',Georgia,serif;font-size:2.6rem}
[data-testid="stForm"] {border:0;padding:0}
.stApp button, [data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"],
[data-testid="stAlertContainer"], [data-testid="stExpander"] details, [data-testid="stDataFrame"] {border-radius:2px}
[data-testid="stTabs"] [role="tablist"] {gap:1.8rem;margin-bottom:1.2rem}
.stApp hr {border:0;height:1px;position:relative;margin:2.8rem 0}
.stApp hr::after {content:"";position:absolute;inset:0 0 auto;border-bottom:1px solid currentColor;opacity:.15}
[data-testid="stImage"] img {aspect-ratio:4/5;object-fit:cover;border-radius:2px}
footer, [data-testid="stDecoration"], .stAppDeployButton {display:none}
</style>"""


def pasang_gaya():
    st.markdown(CSS, unsafe_allow_html=True)
