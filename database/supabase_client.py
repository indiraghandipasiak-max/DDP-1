"""Klien Supabase PER SESI browser.

Penting: klien TIDAK boleh di-cache global (st.cache_resource), karena token login pengguna
tersimpan di klien. Klien global akan membuat pengguna A memakai sesi pengguna B.
"""
import streamlit as st
from supabase import Client, create_client

from config import load_supabase_config


def get_client() -> Client:
    if "_sb" not in st.session_state:
        url, key = load_supabase_config()
        st.session_state["_sb"] = create_client(url, key)
    return st.session_state["_sb"]
