"""Request transaksi. Semua perubahan status lewat fungsi RPC Postgres yang atomic & memvalidasi kepemilikan."""
from database.supabase_client import get_client

REQ_SELECT = ("*, items(title,image_path,listing_type,status), "
              "requester:users!requests_requester_id_fkey(full_name,university), "
              "owner:users!requests_owner_id_fkey(full_name,university)")


def create_request(item_id, request_type, message="", start=None, due=None):
    res = get_client().rpc("create_request", {
        "p_item_id": item_id, "p_type": request_type, "p_message": message or None,
        "p_start": start.isoformat() if start else None, "p_due": due.isoformat() if due else None,
    }).execute()
    return res.data


def incoming(owner_id) -> list:
    return (get_client().table("requests").select(REQ_SELECT).eq("owner_id", owner_id)
            .order("created_at", desc=True).execute().data or [])


def outgoing(user_id) -> list:
    return (get_client().table("requests").select(REQ_SELECT).eq("requester_id", user_id)
            .order("created_at", desc=True).execute().data or [])


def respond(request_id, accept: bool):
    get_client().rpc("respond_request", {"p_request_id": request_id, "p_accept": accept}).execute()


def cancel(request_id):
    get_client().rpc("cancel_request", {"p_request_id": request_id}).execute()


def complete_sale(request_id):
    get_client().rpc("complete_sale", {"p_request_id": request_id}).execute()


def has_open_request(user_id, item_id) -> bool:
    res = (get_client().table("requests").select("id").eq("requester_id", user_id).eq("item_id", item_id)
           .in_("status", ["PENDING", "ACCEPTED"]).limit(1).execute())
    return bool(res.data)
