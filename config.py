"""Konfigurasi aplikasi + pembacaan secrets (Streamlit secrets atau environment variable)."""
import base64
import json
import os

import streamlit as st

APP_NAME = "CampusCycle"
STORAGE_BUCKET = "item-images"
MAX_IMAGE_MB = 2
ALLOWED_IMAGE_EXT = ("jpg", "jpeg", "png", "webp")
CONTACT_HINT = "Contoh: WA 0812xxxxxxx / Line: namaku"


class ConfigError(Exception):
    """Dilempar jika konfigurasi Supabase belum lengkap atau tidak aman."""


def get_secret(key, default=None):
    try:
        if key in st.secrets:
            return st.secrets[key]
    except Exception:  # secrets.toml tidak ada
        pass
    return os.environ.get(key, default)


def _jwt_role(token: str):
    """Baca klaim 'role' dari JWT (tanpa verifikasi) untuk mendeteksi service_role key."""
    try:
        payload = token.split(".")[1]
        payload += "=" * (-len(payload) % 4)
        return json.loads(base64.urlsafe_b64decode(payload)).get("role")
    except Exception:
        return None


def load_supabase_config():
    url = get_secret("SUPABASE_URL")
    key = get_secret("SUPABASE_ANON_KEY")
    if not url or not key or "xxxx" in url:
        raise ConfigError("SUPABASE_URL dan SUPABASE_ANON_KEY belum diisi.")
    if not url.startswith("https://"):
        raise ConfigError("SUPABASE_URL harus diawali https://")
    if _jwt_role(key) == "service_role":
        raise ConfigError("Key yang dipakai adalah service_role. Itu berbahaya: gunakan anon (public) key.")
    return url, key
