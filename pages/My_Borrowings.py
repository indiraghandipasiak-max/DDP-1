import streamlit as st

from components.styles import STATUS_COLOR, badge, empty_state
from services import auth_service, borrowing_service
from utils.helpers import BORROW_STATUS_LABEL, days_left, friendly_error, parse_date

user = auth_service.require_login()
st.title("⏱️ My Borrowings")
if st.session_state.get("flash"):
    st.success(st.session_state.pop("flash"))

borrowing_service.refresh_overdue()
try:
    borrowed, lent = borrowing_service.borrowed_by(user["id"]), borrowing_service.lent_by(user["id"])
except Exception as e:  # noqa: BLE001
    st.error(friendly_error(e))
    st.stop()

# Reminder pengembalian untuk peminjam: terlambat atau jatuh tempo <= 2 hari
for b in borrowed:
    if b["status"] == "RETURNED":
        continue
    d = days_left(b["due_date"])
    title = (b.get("items") or {}).get("title", "barang")
    if d < 0:
        st.error(f"⚠️ **{title}** terlambat {-d} hari. Segera kembalikan ke pemilik.")
    elif d <= 2:
        st.warning(f"⏰ **{title}** jatuh tempo {'hari ini' if d == 0 else f'dalam {d} hari'}.")


def card(b, who_label, who, owner_view):
    with st.container(border=True):
        title = (b.get("items") or {}).get("title", "(barang dihapus)")
        st.markdown(f"**{title}**")
        st.markdown(badge(BORROW_STATUS_LABEL[b["status"]], STATUS_COLOR[b["status"]]), unsafe_allow_html=True)
        st.caption(f"{who_label}: {(who or {}).get('full_name', '-')}")
        st.caption(f"{parse_date(b['start_date']):%d %b %Y} → jatuh tempo **{parse_date(b['due_date']):%d %b %Y}**")
        if b["status"] != "RETURNED":
            d = days_left(b["due_date"])
            st.caption(f"Sisa {d} hari" if d >= 0 else f"Terlambat {-d} hari")
        else:
            st.caption(f"Dikembalikan {b['returned_at'][:10]}")
        if owner_view and b["status"] != "RETURNED":
            if st.button("✅ Konfirmasi barang sudah dikembalikan", key=f"ret_{b['id']}", type="primary"):
                try:
                    borrowing_service.confirm_return(b["id"])
                    st.session_state["flash"] = "Pengembalian dikonfirmasi. Barang tersedia kembali."
                    st.rerun()
                except Exception as e:  # noqa: BLE001
                    st.error(friendly_error(e))


tab_b, tab_l = st.tabs([f"Sedang saya pinjam/sewa ({sum(b['status'] != 'RETURNED' for b in borrowed)})",
                        f"Sedang saya pinjamkan/sewakan ({sum(b['status'] != 'RETURNED' for b in lent)})"])
with tab_b:
    if not borrowed:
        empty_state("📚", "Belum ada barang yang kamu pinjam/sewa")
    for b in borrowed:
        card(b, "Pemilik", b.get("owner"), False)
with tab_l:
    if not lent:
        empty_state("🤝", "Belum ada barangmu yang dipinjam/disewa")
    for b in lent:
        card(b, "Peminjam", b.get("borrower"), True)
