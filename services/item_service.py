"""Operasi database untuk categories, items, kontak, foto, dan wishlist."""
import uuid

from config import STORAGE_BUCKET
from database.supabase_client import get_client
from utils.helpers import TYPE_FILTERS, sort_items
from utils.images import prepare_image

ITEM_SELECT = "*, categories(id,name,icon), users(full_name,university)"


def get_categories() -> list:
    return get_client().table("categories").select("*").order("id").execute().data or []


def image_url(path):
    if not path:
        return None
    return get_client().storage.from_(STORAGE_BUCKET).get_public_url(path).rstrip("?")


def list_items(search="", category_id=None, type_filter="Semua", sort="Terbaru", limit=200, exclude_id=None) -> list:
    q = get_client().table("items").select(ITEM_SELECT).eq("status", "AVAILABLE")
    search = (search or "").strip().replace("%", "").replace(",", " ")
    if search:
        q = q.ilike("title", f"%{search}%")
    if category_id:
        q = q.eq("category_id", category_id)
    types = TYPE_FILTERS.get(type_filter)
    if types:
        q = q.in_("listing_type", list(types))
    if exclude_id:
        q = q.neq("id", exclude_id)
    rows = q.order("created_at", desc=True).limit(limit).execute().data or []
    return sort_items(rows, sort)


def get_item(item_id):
    res = get_client().table("items").select(ITEM_SELECT).eq("id", item_id).limit(1).execute()
    return res.data[0] if res.data else None


def my_items(owner_id) -> list:
    return (get_client().table("items").select(ITEM_SELECT).eq("owner_id", owner_id)
            .order("created_at", desc=True).execute().data or [])


def upload_image(owner_id, filename, data: bytes) -> str:
    """Validasi + proses foto lalu upload ke folder milik user. Return path storage."""
    jpeg = prepare_image(filename, data)
    path = f"{owner_id}/{uuid.uuid4().hex}.jpg"
    get_client().storage.from_(STORAGE_BUCKET).upload(path, jpeg, {"content-type": "image/jpeg"})
    return path


def delete_image(path):
    if path:
        try:
            get_client().storage.from_(STORAGE_BUCKET).remove([path])
        except Exception:  # noqa: BLE001  (gagal hapus file tidak boleh menggagalkan aksi utama)
            pass


def create_item(owner_id, data: dict, contact: str) -> dict:
    payload = {**data, "owner_id": owner_id}
    item = get_client().table("items").insert(payload).execute().data[0]
    try:
        get_client().table("item_contacts").insert({"item_id": item["id"], "contact": contact.strip()}).execute()
    except Exception:
        get_client().table("items").delete().eq("id", item["id"]).execute()   # rollback manual
        raise
    return item


def update_item(item_id, data: dict, contact: str | None = None):
    get_client().table("items").update(data).eq("id", item_id).execute()
    if contact is not None:
        get_client().table("item_contacts").upsert({"item_id": item_id, "contact": contact.strip()}).execute()


def delete_item(item_id, image_path=None):
    res = get_client().table("items").delete().eq("id", item_id).execute()
    if not res.data:
        raise PermissionError("Listing tidak dapat dihapus (bukan milikmu atau sedang ada transaksi aktif).")
    delete_image(image_path)


def get_contact(item_id):
    """None jika tidak ada izin (RLS) atau belum diisi."""
    res = get_client().table("item_contacts").select("contact").eq("item_id", item_id).limit(1).execute()
    return res.data[0]["contact"] if res.data else None


# ---------- wishlist ----------
def wishlist_ids(user_id) -> set:
    rows = get_client().table("wishlist").select("item_id").eq("user_id", user_id).execute().data or []
    return {r["item_id"] for r in rows}


def toggle_wishlist(user_id, item_id) -> bool:
    """Return True jika sekarang ada di wishlist."""
    tbl = get_client().table("wishlist")
    if item_id in wishlist_ids(user_id):
        tbl.delete().eq("user_id", user_id).eq("item_id", item_id).execute()
        return False
    tbl.insert({"user_id": user_id, "item_id": item_id}).execute()
    return True


def wishlist_items(user_id) -> list:
    ids = list(wishlist_ids(user_id))
    if not ids:
        return []
    return get_client().table("items").select(ITEM_SELECT).in_("id", ids).execute().data or []
