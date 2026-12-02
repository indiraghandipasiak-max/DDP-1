from datetime import date, timedelta

import streamlit as st

from components.item_card import render_grid
from components.styles import STATUS_COLOR, badge
from config import CONTACT_HINT  # noqa: F401  (dipakai halaman lain)
from services import auth_service, item_service, request_service
from utils.helpers import (CONDITION_LABEL, ITEM_STATUS_LABEL, REQUEST_TYPE_LABEL, TYPE_LABEL, friendly_error,
                           price_text, rupiah)
from utils.validators import validate_request_dates

TYPE_OPTIONS = {"SALE": ["BUY"], "RENT": ["RENT"], "BOTH": ["BUY", "RENT"], "LEND": ["BORROW"]}


def render_item_detail(item_id):
    item = item_service.get_item(item_id)
    if st.button("← Kembali ke Explore"):
        st.session_state.pop("selected_item", None)
        st.rerun()
    if not item:
        st.error("Barang tidak ditemukan atau sudah dihapus.")
        return
    user = auth_service.current_user()
    is_owner = bool(user and user["id"] == item["owner_id"])
    cat, owner = item.get("categories") or {}, item.get("users") or {}

    left, right = st.columns([5, 4], gap="large")
    with left:
        url = item_service.image_url(item.get("image_path"))
        if url:
            st.image(url, use_container_width=True)
        else:
            st.markdown(f'<div class="cc-placeholder" style="height:320px">{cat.get("icon", "📦")}</div>', unsafe_allow_html=True)
    with right:
        st.title(item["title"])
        st.markdown(badge(TYPE_LABEL[item["listing_type"]]) + badge(cat.get("name", "-"), "gray")
                    + badge(CONDITION_LABEL[item["condition"]], "gray")
                    + badge(ITEM_STATUS_LABEL[item["status"]], STATUS_COLOR[item["status"]]), unsafe_allow_html=True)
        st.markdown(f"### {price_text(item)}")
        st.caption(f"Pemilik: **{owner.get('full_name', '-')}**" + (f" · {owner['university']}" if owner.get("university") else ""))
        _contact_block(item, user, is_owner)
        if user and not is_owner:
            _wishlist_button(user, item_id)

    st.subheader("Deskripsi")
    st.write(item["description"])
    if item.get("specifications"):
        st.subheader("Spesifikasi")
        st.write(item["specifications"])

    st.divider()
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    if is_owner:
        st.info("Ini listing milikmu. Kelola di halaman **My Listings**.")
    elif item["status"] != "AVAILABLE":
        st.warning(f"Barang ini sedang tidak tersedia ({ITEM_STATUS_LABEL[item['status']]}).")
    elif not user:
        st.info("Masuk untuk mengajukan transaksi.")
        st.page_link("pages/Login.py", label="Masuk / Daftar", icon="🔑")
    elif request_service.has_open_request(user["id"], item_id):
        st.info("Kamu sudah memiliki request aktif untuk barang ini. Pantau di halaman **Requests**.")
    else:
        _request_form(item)

    similar = item_service.list_items(category_id=item["category_id"], exclude_id=item_id, limit=3)
    if similar:
        st.subheader("Barang serupa")
        render_grid(similar, "sim")


def _contact_block(item, user, is_owner):
    if not user:
        st.caption("🔒 Masuk untuk melihat kontak pemilik.")
        return
    contact = item_service.get_contact(item["id"])   # dibatasi RLS di database
    if contact:
        st.success(f"Kontak: {contact}")
    elif item["contact_visibility"] == "AFTER_ACCEPT":
        st.caption("🔒 Kontak ditampilkan setelah pemilik menerima request-mu.")


def _wishlist_button(user, item_id):
    in_list = item_id in item_service.wishlist_ids(user["id"])
    if st.button("💔 Hapus dari wishlist" if in_list else "🤍 Simpan ke wishlist", key=f"wl_{item_id}"):
        item_service.toggle_wishlist(user["id"], item_id)
        st.rerun()


def _request_form(item):
    st.subheader("Ajukan transaksi")
    options = TYPE_OPTIONS[item["listing_type"]]
    rtype = options[0]
    if len(options) > 1:
        rtype = st.radio("Pilih jenis", options, format_func=lambda x: REQUEST_TYPE_LABEL[x], horizontal=True)
    start = due = None
    if rtype in ("RENT", "BORROW"):
        c1, c2 = st.columns(2)
        start = c1.date_input("Tanggal mulai", value=date.today(), min_value=date.today())
        due = c2.date_input("Jatuh tempo", value=date.today() + timedelta(days=3), min_value=date.today() + timedelta(days=1))
        if rtype == "RENT" and start and due and due > start:
            st.caption(f"Estimasi biaya sewa: **{rupiah(float(item['rent_price_per_day']) * (due - start).days)}** ({(due - start).days} hari)")
    message = st.text_area("Pesan untuk pemilik (opsional)", max_chars=500)
    if st.button(f"Ajukan {REQUEST_TYPE_LABEL[rtype]}", type="primary"):
        errs = validate_request_dates(start, due) if rtype != "BUY" else []
        if errs:
            for e in errs:
                st.error(e)
            return
        try:
            with st.spinner("Mengirim request…"):
                request_service.create_request(item["id"], rtype, message, start, due)
            st.session_state["flash"] = "Request terkirim! Pantau statusnya di halaman Requests."
            st.rerun()
        except Exception as e:  # noqa: BLE001
            st.error(friendly_error(e))
