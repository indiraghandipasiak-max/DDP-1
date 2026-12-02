"""Borrowing tracker: peminjaman & penyewaan."""
from database.supabase_client import get_client

SELECT = ("*, items(title,image_path), "
          "borrower:users!borrowings_borrower_id_fkey(full_name), "
          "owner:users!borrowings_owner_id_fkey(full_name)")


def refresh_overdue():
    """Tandai ONGOING yang lewat jatuh tempo sebagai OVERDUE. Gagal diam-diam agar tidak mengganggu halaman."""
    try:
        get_client().rpc("refresh_overdue", {}).execute()
    except Exception:  # noqa: BLE001
        pass


def borrowed_by(user_id) -> list:
    return (get_client().table("borrowings").select(SELECT).eq("borrower_id", user_id)
            .order("due_date").execute().data or [])


def lent_by(user_id) -> list:
    return (get_client().table("borrowings").select(SELECT).eq("owner_id", user_id)
            .order("due_date").execute().data or [])


def confirm_return(borrowing_id):
    get_client().rpc("confirm_return", {"p_borrowing_id": borrowing_id}).execute()
