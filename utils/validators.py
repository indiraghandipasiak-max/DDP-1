"""Validasi input. Setiap fungsi mengembalikan list pesan error (kosong = valid)."""
import re
from datetime import date

from utils.helpers import CONDITION_LABEL, TYPE_LABEL

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_listing(title, description, category_id, condition, listing_type,
                     sale_price, rent_price, contact) -> list:
    errors = []
    if not (title or "").strip():
        errors.append("Nama barang wajib diisi.")
    elif not 3 <= len(title.strip()) <= 100:
        errors.append("Nama barang harus 3-100 karakter.")
    if not (description or "").strip():
        errors.append("Deskripsi tidak boleh kosong.")
    if category_id in (None, ""):
        errors.append("Kategori wajib dipilih.")
    if condition not in CONDITION_LABEL:
        errors.append("Kondisi barang tidak valid.")
    if listing_type not in TYPE_LABEL:
        errors.append("Tipe transaksi tidak valid.")
    else:
        if listing_type in ("SALE", "BOTH") and not _valid_price(sale_price):
            errors.append("Harga jual harus berupa angka lebih dari 0.")
        if listing_type in ("RENT", "BOTH") and not _valid_price(rent_price):
            errors.append("Tarif sewa per hari harus berupa angka lebih dari 0.")
    if not (contact or "").strip():
        errors.append("Kontak wajib diisi (WA/Line/Instagram).")
    return errors


def _valid_price(value) -> bool:
    try:
        return float(value) > 0
    except (TypeError, ValueError):
        return False


def validate_request_dates(start, due, today=None) -> list:
    today = today or date.today()
    errors = []
    if start is None or due is None:
        return ["Tanggal mulai dan jatuh tempo wajib diisi."]
    if start < today:
        errors.append("Tanggal mulai tidak boleh di masa lalu.")
    if due <= start:
        errors.append("Jatuh tempo harus setelah tanggal mulai.")
    if (due - start).days > 365:
        errors.append("Durasi maksimal 365 hari.")
    return errors


def validate_registration(email, password, full_name) -> list:
    errors = []
    if not EMAIL_RE.match((email or "").strip()):
        errors.append("Format email tidak valid.")
    if len(password or "") < 8:
        errors.append("Password minimal 8 karakter.")
    if not (full_name or "").strip():
        errors.append("Nama lengkap wajib diisi.")
    return errors
