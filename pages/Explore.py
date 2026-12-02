import streamlit as st

from components.filters import render_filters
from components.item_card import render_grid
from components.item_detail import render_item_detail
from components.styles import empty_state
from services import item_service
from utils.helpers import friendly_error

if st.session_state.get("selected_item"):
    try:
        render_item_detail(st.session_state["selected_item"])
    except Exception as e:  # noqa: BLE001
        st.error(friendly_error(e))
    st.stop()

st.title("Explore Marketplace")
try:
    categories = item_service.get_categories()
    f = render_filters(categories)
    with st.spinner("Memuat barang…"):
        items = item_service.list_items(**f)
except Exception as e:  # noqa: BLE001
    st.error(friendly_error(e))
    st.stop()

st.caption(f"{len(items)} barang ditemukan")
if items:
    render_grid(items, "ex")
else:
    empty_state("🔍", "Tidak ada barang yang cocok", "Coba ubah kata kunci atau filter.")
