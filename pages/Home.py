import streamlit as st

from components.item_card import render_grid
from components.styles import empty_state
from services import item_service
from utils.helpers import friendly_error

st.markdown("""<div class="cc-hero"><h1>♻️ CampusCycle</h1>
<p>Beli, sewa, dan pinjam barang antarmahasiswa. Hemat, praktis, dan terdokumentasi.</p></div>""", unsafe_allow_html=True)

query = st.text_input("Cari barang", placeholder="Cari barang: kalkulator, buku, kipas…", label_visibility="collapsed", key="home_q")
if st.button("Cari di Explore", type="primary"):
    st.session_state["f_search"] = query
    st.session_state.pop("selected_item", None)
    st.switch_page("pages/Explore.py")

try:
    categories = item_service.get_categories()
    latest = item_service.list_items(limit=6)
except Exception as e:  # noqa: BLE001
    st.error(friendly_error(e))
    st.stop()

st.subheader("Kategori")
if categories:
    cols = st.columns(4)
    for i, c in enumerate(categories):
        if cols[i % 4].button(f"{c['icon']}  {c['name']}", key=f"cat_{c['id']}", use_container_width=True):
            st.session_state["f_category"] = f"{c['icon']} {c['name']}"
            st.session_state.pop("selected_item", None)
            st.switch_page("pages/Explore.py")
else:
    empty_state("🗂️", "Kategori belum tersedia", "Jalankan sql/seed.sql di Supabase.")

st.subheader("Barang terbaru")
if latest:
    render_grid(latest, "home")
    if st.button("Lihat semua barang →"):
        st.session_state.pop("selected_item", None)
        st.switch_page("pages/Explore.py")
else:
    empty_state("📭", "Belum ada listing", "Jadilah yang pertama menawarkan barang!")
