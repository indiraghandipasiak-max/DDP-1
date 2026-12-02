"""CampusCycle - entry point. Jalankan: streamlit run app.py"""
import streamlit as st

st.set_page_config(page_title="CampusCycle", page_icon="♻️", layout="wide")

from components.navbar import render_sidebar  # noqa: E402
from components.styles import inject_css  # noqa: E402
from config import ConfigError, load_supabase_config  # noqa: E402
from services import auth_service  # noqa: E402

inject_css()

try:
    load_supabase_config()
except ConfigError as err:
    st.title("♻️ CampusCycle")
    st.error(f"Konfigurasi belum siap: {err}")
    st.markdown("Buat file `.streamlit/secrets.toml` (lokal) atau isi **Secrets** di Streamlit Cloud:")
    st.code('SUPABASE_URL = "https://xxxx.supabase.co"\nSUPABASE_ANON_KEY = "anon-public-key"', language="toml")
    st.stop()

home = st.Page("pages/Home.py", title="Home", icon="🏠", default=True)
explore = st.Page("pages/Explore.py", title="Explore", icon="🔎")

if auth_service.current_user():
    pages = {
        "Marketplace": [home, explore],
        "Akun saya": [
            st.Page("pages/Add_Listing.py", title="Tambah Listing", icon="➕"),
            st.Page("pages/My_Listings.py", title="My Listings", icon="📦"),
            st.Page("pages/Requests.py", title="Requests", icon="📨"),
            st.Page("pages/My_Borrowings.py", title="My Borrowings", icon="⏱️"),
            st.Page("pages/Profile.py", title="Profil & Wishlist", icon="👤"),
        ],
    }
else:
    pages = {"Marketplace": [home, explore], "Akun": [st.Page("pages/Login.py", title="Masuk / Daftar", icon="🔑")]}

nav = st.navigation(pages)
render_sidebar()
nav.run()
