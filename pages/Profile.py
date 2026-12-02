import streamlit as st

from components.item_card import render_grid
from components.styles import empty_state
from services import auth_service, item_service
from utils.helpers import friendly_error

user = auth_service.require_login()
st.title("👤 Profil & Wishlist")
profile = auth_service.get_profile(force=True)

tab_p, tab_w = st.tabs(["Profil", "Wishlist"])
with tab_p:
    st.caption(f"Email: {user['email']} (tidak ditampilkan ke pengguna lain)")
    name = st.text_input("Nama lengkap", profile.get("full_name", ""))
    univ = st.text_input("Universitas", profile.get("university") or "")
    major = st.text_input("Jurusan", profile.get("major") or "")
    bio = st.text_area("Bio singkat", profile.get("bio") or "", max_chars=500)
    if st.button("Simpan profil", type="primary"):
        if not name.strip():
            st.error("Nama lengkap wajib diisi.")
        else:
            try:
                auth_service.update_profile(name, univ, major, bio)
                st.success("Profil diperbarui.")
            except Exception as e:  # noqa: BLE001
                st.error(friendly_error(e))
with tab_w:
    try:
        items = item_service.wishlist_items(user["id"])
    except Exception as e:  # noqa: BLE001
        st.error(friendly_error(e))
        st.stop()
    if items:
        render_grid(items, "wl")
    else:
        empty_state("🤍", "Wishlist masih kosong", "Simpan barang dari halaman detail.")
