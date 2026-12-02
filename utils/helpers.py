"""Fungsi bantu murni (tanpa Streamlit) agar mudah di-unit-test."""
from datetime import date, datetime

TYPE_LABEL = {"SALE": "Dijual", "RENT": "Disewakan", "BOTH": "Dijual & Disewakan", "LEND": "Dipinjamkan (gratis)"}
TYPE_FILTERS = {"Semua": None, "Beli": ("SALE", "BOTH"), "Sewa": ("RENT", "BOTH"), "Pinjam": ("LEND",)}
CONDITION_LABEL = {"NEW": "Baru", "LIKE_NEW": "Seperti baru", "GOOD": "Baik", "FAIR": "Cukup"}
ITEM_STATUS_LABEL = {"AVAILABLE": "Tersedia", "RESERVED": "Dipesan", "ON_LOAN": "Sedang dipinjam/disewa", "SOLD": "Terjual"}
REQUEST_TYPE_LABEL = {"BUY": "Beli", "RENT": "Sewa", "BORROW": "Pinjam"}
REQUEST_STATUS_LABEL = {"PENDING": "Menunggu", "ACCEPTED": "Diterima", "REJECTED": "Ditolak",
                        "CANCELLED": "Dibatalkan", "COMPLETED": "Selesai"}
BORROW_STATUS_LABEL = {"ONGOING": "Berjalan", "OVERDUE": "Terlambat", "RETURNED": "Dikembalikan"}
SORT_OPTIONS = ["Terbaru", "Harga jual terendah", "Tarif sewa terendah"]


def rupiah(value) -> str:
    if value is None:
        return "-"
    return "Rp " + f"{int(round(float(value))):,}".replace(",", ".")


def price_text(item: dict) -> str:
    t = item.get("listing_type")
    if t == "SALE":
        return rupiah(item.get("sale_price"))
    if t == "RENT":
        return f"{rupiah(item.get('rent_price_per_day'))}/hari"
    if t == "BOTH":
        return f"{rupiah(item.get('sale_price'))} · {rupiah(item.get('rent_price_per_day'))}/hari"
    return "Gratis dipinjam"


def parse_date(value):
    if isinstance(value, date):
        return value
    return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()


def days_left(due, today=None) -> int:
    """Positif = sisa hari, negatif = hari keterlambatan."""
    today = today or date.today()
    return (parse_date(due) - today).days


def sort_items(items: list, sort: str) -> list:
    if sort == "Harga jual terendah":
        return sorted(items, key=lambda i: (i.get("sale_price") is None, i.get("sale_price") or 0))
    if sort == "Tarif sewa terendah":
        return sorted(items, key=lambda i: (i.get("rent_price_per_day") is None, i.get("rent_price_per_day") or 0))
    return sorted(items, key=lambda i: i.get("created_at") or "", reverse=True)


def friendly_error(exc: Exception) -> str:
    """Ubah exception Supabase/PostgREST menjadi pesan yang ramah pengguna."""
    msg = getattr(exc, "message", None) or str(exc)
    low = msg.lower()
    if "uq_requests_one_pending_per_user" in msg:
        return "Kamu sudah punya request yang masih menunggu untuk barang ini."
    if "uq_requests_one_accepted_per_item" in msg:
        return "Barang ini sudah memiliki transaksi aktif."
    if "invalid login credentials" in low:
        return "Email atau password salah."
    if "email not confirmed" in low:
        return "Email belum dikonfirmasi. Cek inbox kamu."
    if "already registered" in low or "already been registered" in low:
        return "Email sudah terdaftar. Silakan masuk."
    if "row-level security" in low or "permission denied" in low:
        return "Kamu tidak memiliki izin untuk melakukan aksi ini."
    if "failed to establish" in low or "connection" in low or "timed out" in low:
        return "Tidak dapat terhubung ke server. Periksa koneksi internet lalu coba lagi."
    return msg
