import streamlit as st

from services import auth_service
from utils.validators import validate_registration

st.title("Masuk ke CampusCycle")
tab_in, tab_up = st.tabs(["Masuk", "Daftar"])

with tab_in:
    email = st.text_input("Email", key="li_email")
    password = st.text_input("Password", type="password", key="li_pw")
    if st.button("Masuk", type="primary", key="li_btn"):
        if not email or not password:
            st.error("Email dan password wajib diisi.")
        else:
            with st.spinner("Memproses…"):
                ok, msg = auth_service.sign_in(email, password)
            if ok:
                st.rerun()
            else:
                st.error(msg)

with tab_up:
    name = st.text_input("Nama lengkap", key="su_name")
    univ = st.text_input("Universitas / kampus", key="su_univ")
    email2 = st.text_input("Email", key="su_email")
    pw2 = st.text_input("Password (min. 8 karakter)", type="password", key="su_pw")
    if st.button("Buat akun", type="primary", key="su_btn"):
        errors = validate_registration(email2, pw2, name)
        for e in errors:
            st.error(e)
        if not errors:
            with st.spinner("Membuat akun…"):
                ok, msg, logged_in = auth_service.sign_up(email2, pw2, name, univ)
            if ok and logged_in:
                st.rerun()
            elif ok:
                st.success(msg)
            else:
                st.error(msg)
