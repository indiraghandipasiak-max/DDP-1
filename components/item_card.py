import streamlit as st

from components.styles import STATUS_COLOR, badge
from services import item_service
from utils.helpers import CONDITION_LABEL, ITEM_STATUS_LABEL, TYPE_LABEL, price_text


def open_item(item_id):
    """Simpan item terpilih lalu pindah ke Explore (yang menampilkan detail)."""
    st.session_state["selected_item"] = item_id
    st.switch_page("pages/Explore.py")


def render_item_card(item: dict, key_prefix: str):
    cat = item.get("categories") or {}
    with st.container(border=True):
        url = item_service.image_url(item.get("image_path"))
        if url:
            st.image(url, use_container_width=True)
        else:
            st.markdown(f'<div class="cc-placeholder">{cat.get("icon", "📦")}</div>', unsafe_allow_html=True)
        st.markdown(f"**{item['title']}**")
        st.markdown(
            badge(TYPE_LABEL[item["listing_type"]]) + badge(cat.get("name", "-"), "gray")
            + badge(CONDITION_LABEL[item["condition"]], "gray"), unsafe_allow_html=True)
        st.markdown(f'<span class="cc-price">{price_text(item)}</span>', unsafe_allow_html=True)
        if item["status"] != "AVAILABLE":
            st.markdown(badge(ITEM_STATUS_LABEL[item["status"]], STATUS_COLOR[item["status"]]), unsafe_allow_html=True)
        if st.button("Lihat detail", key=f"{key_prefix}_{item['id']}", use_container_width=True):
            open_item(item["id"])


def render_grid(items: list, key_prefix: str, cols=3):
    for i in range(0, len(items), cols):
        row = st.columns(cols)
        for col, item in zip(row, items[i:i + cols]):
            with col:
                render_item_card(item, key_prefix)
