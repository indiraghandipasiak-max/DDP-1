import streamlit as st

from components.styles import STATUS_COLOR, badge, empty_state
from services import auth_service, item_service, request_service
from utils.helpers import REQUEST_STATUS_LABEL, REQUEST_TYPE_LABEL, friendly_error, parse_date, rupiah

user = auth_service.require_login()
st.title("📨 Requests")
if st.session_state.get("flash"):
    st.success(st.session_state.pop("flash"))


def act(fn, *args, ok_msg):
    try:
        fn(*args)
        st.session_state["flash"] = ok_msg
        st.rerun()
    except Exception as e:  # noqa: BLE001
        st.error(friendly_error(e))


def summary(r, who_label, who):
    item = r.get("items") or {}
    st.markdown(f"**{item.get('title', '(barang dihapus)')}**  ·  {REQUEST_TYPE_LABEL[r['request_type']]}")
    st.markdown(badge(REQUEST_STATUS_LABEL[r["status"]], STATUS_COLOR[r["status"]]), unsafe_allow_html=True)
    st.caption(f"{who_label}: {(who or {}).get('full_name', '-')}  ·  diajukan {r['created_at'][:10]}")
    if r["request_type"] != "BUY":
        st.caption(f"Periode: {parse_date(r['start_date']):%d %b %Y} → {parse_date(r['due_date']):%d %b %Y}")
    if r.get("agreed_price") is not None:
        st.caption(f"Nilai: {rupiah(r['agreed_price']) if r['agreed_price'] else 'Gratis'}")
    if r.get("message"):
        st.caption(f"💬 {r['message']}")


try:
    incoming, outgoing = request_service.incoming(user["id"]), request_service.outgoing(user["id"])
except Exception as e:  # noqa: BLE001
    st.error(friendly_error(e))
    st.stop()

pending_in = sum(1 for r in incoming if r["status"] == "PENDING")
tab_in, tab_out = st.tabs([f"Masuk ({pending_in} menunggu)", "Pengajuan saya"])

with tab_in:
    if not incoming:
        empty_state("📭", "Belum ada request masuk", "Request untuk barangmu akan muncul di sini.")
    for r in incoming:
        with st.container(border=True):
            summary(r, "Pengaju", r.get("requester"))
            if r["status"] == "PENDING":
                a, b, _ = st.columns([1, 1, 3])
                if a.button("✅ Terima", key=f"acc_{r['id']}", type="primary"):
                    act(request_service.respond, r["id"], True,
                        ok_msg="Request diterima. Request lain untuk barang ini otomatis ditolak.")
                if b.button("❌ Tolak", key=f"rej_{r['id']}"):
                    act(request_service.respond, r["id"], False, ok_msg="Request ditolak.")
            elif r["status"] == "ACCEPTED" and r["request_type"] == "BUY":
                st.info("Setelah barang diserahkan & dibayar, tandai transaksi selesai.")
                if st.button("🏁 Tandai selesai (barang terjual)", key=f"done_{r['id']}"):
                    act(request_service.complete_sale, r["id"], ok_msg="Transaksi selesai.")
            elif r["status"] == "ACCEPTED":
                st.info("Pantau pengembalian di halaman **My Borrowings**.")

with tab_out:
    if not outgoing:
        empty_state("🛒", "Kamu belum mengajukan request", "Cari barang di Explore lalu ajukan beli/sewa/pinjam.")
    for r in outgoing:
        with st.container(border=True):
            summary(r, "Pemilik", r.get("owner"))
            if r["status"] == "PENDING":
                if st.button("Batalkan request", key=f"can_{r['id']}"):
                    act(request_service.cancel, r["id"], ok_msg="Request dibatalkan.")
            elif r["status"] in ("ACCEPTED", "COMPLETED"):
                contact = item_service.get_contact(r["item_id"])
                if contact:
                    st.success(f"Kontak pemilik: {contact}")
