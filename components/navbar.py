import streamlit as st

from config import APP_NAME
from services import auth_service


def render_sidebar():
    with st.sidebar:
        st.markdown(f"## ♻️ {APP_NAME}")
        st.caption("Marketplace mahasiswa: beli, sewa, pinjam.")
        user = auth_service.current_user()
        st.divider()
        if user:
            profile = auth_service.get_profile() or {}
            st.markdown(f"**{profile.get('full_name', user['email'])}**")
            st.caption(user["email"])
            if st.button("Keluar", use_container_width=True):
                auth_service.sign_out()
                st.rerun()
        else:
            st.caption("Kamu belum masuk. Masuk untuk menawarkan barang dan mengajukan request.")
