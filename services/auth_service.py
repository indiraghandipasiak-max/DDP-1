"""Autentikasi via Supabase Auth. Password tidak pernah disentuh/disimpan oleh aplikasi ini."""
import streamlit as st

from database.supabase_client import get_client
from utils.helpers import friendly_error

_KEYS = ("user", "profile")


def current_user():
    return st.session_state.get("user")


def sign_up(email: str, password: str, full_name: str, university: str = ""):
    """Return (ok, message, logged_in). Jika konfirmasi email aktif, logged_in=False."""
    try:
        res = get_client().auth.sign_up({
            "email": email.strip(), "password": password,
            "options": {"data": {"full_name": full_name.strip(), "university": university.strip()}},
        })
    except Exception as e:  # noqa: BLE001
        return False, friendly_error(e), False
    if res.session and res.user:
        _store(res.user)
        return True, "Akun berhasil dibuat.", True
    return True, "Akun dibuat. Cek email kamu untuk konfirmasi, lalu masuk.", False


def sign_in(email: str, password: str):
    try:
        res = get_client().auth.sign_in_with_password({"email": email.strip(), "password": password})
    except Exception as e:  # noqa: BLE001
        return False, friendly_error(e)
    _store(res.user)
    return True, "Berhasil masuk."


def sign_out():
    try:
        get_client().auth.sign_out()
    except Exception:  # noqa: BLE001
        pass
    for k in list(st.session_state.keys()):
        del st.session_state[k]


def _store(user):
    st.session_state["user"] = {"id": str(user.id), "email": user.email}
    st.session_state.pop("profile", None)


def get_profile(force=False):
    u = current_user()
    if not u:
        return None
    if force or "profile" not in st.session_state:
        res = get_client().table("users").select("*").eq("id", u["id"]).limit(1).execute()
        st.session_state["profile"] = res.data[0] if res.data else {"id": u["id"], "full_name": u["email"]}
    return st.session_state["profile"]


def update_profile(full_name, university, major, bio):
    u = current_user()
    get_client().table("users").update({
        "full_name": full_name.strip(), "university": university.strip() or None,
        "major": major.strip() or None, "bio": bio.strip() or None,
    }).eq("id", u["id"]).execute()
    return get_profile(force=True)


def require_login():
    """Dipanggil di awal halaman privat. Menghentikan halaman jika sesi tidak valid/kedaluwarsa."""
    u = current_user()
    ok = False
    if u:
        try:
            ok = get_client().auth.get_session() is not None   # refresh token otomatis bila perlu
        except Exception:  # noqa: BLE001
            ok = False
    if not ok:
        st.session_state.pop("user", None)
        st.session_state["flash"] = "Sesi berakhir. Silakan masuk kembali."
        st.rerun()   # navigasi dibangun ulang dalam mode tamu (halaman Login tersedia)
    return current_user()
