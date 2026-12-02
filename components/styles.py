import streamlit as st

CSS = """
<style>
.block-container {padding-top: 2rem; max-width: 1180px;}
#MainMenu, footer {visibility: hidden;}
h1, h2, h3 {letter-spacing: -0.02em;}
.cc-hero {background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%); color: #fff;
  padding: 2.2rem 2rem; border-radius: 18px; margin-bottom: 1.5rem;}
.cc-hero h1 {color:#fff; margin:0 0 .3rem 0; font-size: 2.2rem;}
.cc-hero p {margin:0; opacity:.9; font-size:1.05rem;}
.cc-badge {display:inline-block; padding:2px 10px; border-radius:999px; font-size:.75rem; font-weight:600;
  background:#EEF2FF; color:#4338CA; margin-right:4px;}
.cc-badge.green {background:#DCFCE7; color:#166534;}
.cc-badge.amber {background:#FEF3C7; color:#92400E;}
.cc-badge.red   {background:#FEE2E2; color:#991B1B;}
.cc-badge.gray  {background:#F3F4F6; color:#374151;}
.cc-price {font-weight:700; font-size:1.05rem; color:#111827;}
.cc-muted {color:#6B7280; font-size:.85rem;}
.cc-placeholder {height:180px; display:flex; align-items:center; justify-content:center; font-size:3rem;
  background:#F4F6FB; border-radius:10px;}
div[data-testid="stImage"] img {height:180px; object-fit:cover; border-radius:10px;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:14px;}
.cc-empty {text-align:center; padding:3rem 1rem; color:#6B7280; background:#F9FAFB; border-radius:14px;
  border:1px dashed #D1D5DB;}
.stButton > button {border-radius:10px; font-weight:600;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def badge(text, color=""):
    return f'<span class="cc-badge {color}">{text}</span>'


STATUS_COLOR = {"AVAILABLE": "green", "PENDING": "amber", "ACCEPTED": "green", "REJECTED": "red", "CANCELLED": "gray",
                "COMPLETED": "gray", "ONGOING": "green", "OVERDUE": "red", "RETURNED": "gray", "RESERVED": "amber",
                "ON_LOAN": "amber", "SOLD": "gray"}


def empty_state(icon, title, hint=""):
    st.markdown(f'<div class="cc-empty"><div style="font-size:2.5rem">{icon}</div>'
                f'<b>{title}</b><br><span>{hint}</span></div>', unsafe_allow_html=True)
