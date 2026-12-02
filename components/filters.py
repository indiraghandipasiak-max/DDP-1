import streamlit as st

from utils.helpers import SORT_OPTIONS, TYPE_FILTERS


def render_filters(categories: list) -> dict:
    """Widget memakai key supaya Home bisa mengisi filter sebelum pindah halaman."""
    names = ["Semua kategori"] + [f"{c['icon']} {c['name']}" for c in categories]
    st.session_state.setdefault("f_category", names[0])
    if st.session_state["f_category"] not in names:
        st.session_state["f_category"] = names[0]
    c1, c2 = st.columns([3, 2])
    search = c1.text_input("Cari barang", key="f_search", placeholder="Cari nama barang, mis. kalkulator…",
                           label_visibility="collapsed")
    category = c2.selectbox("Kategori", names, key="f_category", label_visibility="collapsed")
    c3, c4 = st.columns([3, 2])
    type_filter = c3.radio("Tipe transaksi", list(TYPE_FILTERS), horizontal=True, key="f_type",
                           label_visibility="collapsed")
    sort = c4.selectbox("Urutkan", SORT_OPTIONS, key="f_sort", label_visibility="collapsed")
    cat_id = None if category == names[0] else categories[names.index(category) - 1]["id"]
    return {"search": search, "category_id": cat_id, "type_filter": type_filter, "sort": sort}
