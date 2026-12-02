import streamlit as st

from components.styles import STATUS_COLOR, badge, empty_state
from config import ALLOWED_IMAGE_EXT, CONTACT_HINT
from services import auth_service, item_service
from utils.helpers import CONDITION_LABEL, ITEM_STATUS_LABEL, TYPE_LABEL, friendly_error, price_text
from utils.validators import validate_listing

user = auth_service.require_login()
st.title("📦 My Listings")
if st.session_state.get("flash"):
    st.success(st.session_state.pop("flash"))

try:
    items = item_service.my_items(user["id"])
    categories = item_service.get_categories()
except Exception as e:  # noqa: BLE001
    st.error(friendly_error(e))
    st.stop()
cat_ids = [c["id"] for c in categories]
cat_label = {c["id"]: f"{c['icon']} {c['name']}" for c in categories}

if not items:
    empty_state("📭", "Kamu belum punya listing", "Buka menu Tambah Listing untuk mulai menawarkan barang.")
    st.stop()

for it in items:
    iid = it["id"]
    with st.container(border=True):
        c_img, c_info = st.columns([1, 4])
        url = item_service.image_url(it.get("image_path"))
        with c_img:
            if url:
                st.image(url, use_container_width=True)
            else:
                st.markdown('<div class="cc-placeholder">📦</div>', unsafe_allow_html=True)
        with c_info:
            st.markdown(f"**{it['title']}**")
            st.markdown(badge(TYPE_LABEL[it["listing_type"]]) + badge(ITEM_STATUS_LABEL[it["status"]], STATUS_COLOR[it["status"]]),
                        unsafe_allow_html=True)
            st.write(price_text(it))
        with st.expander("✏️ Edit"):
            title = st.text_input("Nama barang", it["title"], key=f"t_{iid}")
            desc = st.text_area("Deskripsi", it["description"], key=f"d_{iid}")
            specs = st.text_area("Spesifikasi", it.get("specifications") or "", key=f"s_{iid}")
            e1, e2 = st.columns(2)
            cat = e1.selectbox("Kategori", cat_ids, index=cat_ids.index(it["category_id"]), format_func=cat_label.get, key=f"c_{iid}")
            cond = e2.selectbox("Kondisi", list(CONDITION_LABEL), index=list(CONDITION_LABEL).index(it["condition"]),
                                format_func=CONDITION_LABEL.get, key=f"k_{iid}")
            lt = st.radio("Tipe", list(TYPE_LABEL), index=list(TYPE_LABEL).index(it["listing_type"]),
                          format_func=TYPE_LABEL.get, horizontal=True, key=f"l_{iid}")
            p1, p2 = st.columns(2)
            sp = p1.number_input("Harga jual", min_value=0, step=5000, value=int(it.get("sale_price") or 0), key=f"sp_{iid}") if lt in ("SALE", "BOTH") else None
            rp = p2.number_input("Tarif sewa/hari", min_value=0, step=1000, value=int(it.get("rent_price_per_day") or 0), key=f"rp_{iid}") if lt in ("RENT", "BOTH") else None
            contact = st.text_input("Kontak", item_service.get_contact(iid) or "", placeholder=CONTACT_HINT, key=f"ct_{iid}")
            vis = st.radio("Privasi kontak", ["AFTER_ACCEPT", "ALL_USERS"], horizontal=True, key=f"v_{iid}",
                           index=["AFTER_ACCEPT", "ALL_USERS"].index(it["contact_visibility"]),
                           format_func={"AFTER_ACCEPT": "Setelah request diterima", "ALL_USERS": "Semua pengguna login"}.get)
            new_photo = st.file_uploader("Ganti foto (opsional)", type=list(ALLOWED_IMAGE_EXT), key=f"f_{iid}")
            if st.button("Simpan perubahan", key=f"save_{iid}", type="primary"):
                errs = validate_listing(title, desc, cat, cond, lt, sp, rp, contact)
                if errs:
                    for e in errs:
                        st.error(e)
                else:
                    new_path = None
                    try:
                        data = {"title": title.strip(), "description": desc.strip(), "specifications": specs.strip() or None,
                                "category_id": cat, "condition": cond, "listing_type": lt, "contact_visibility": vis,
                                "sale_price": sp if lt in ("SALE", "BOTH") else None,
                                "rent_price_per_day": rp if lt in ("RENT", "BOTH") else None}
                        if new_photo:
                            new_path = item_service.upload_image(user["id"], new_photo.name, new_photo.getvalue())
                            data["image_path"] = new_path
                        item_service.update_item(iid, data, contact)
                        if new_path:
                            item_service.delete_image(it.get("image_path"))
                        st.session_state["flash"] = "Listing berhasil diperbarui."
                        st.rerun()
                    except ValueError as e:
                        st.error(str(e))
                    except Exception as e:  # noqa: BLE001
                        item_service.delete_image(new_path)
                        st.error(friendly_error(e))
        with st.expander("🗑️ Hapus"):
            sure = st.checkbox("Saya yakin ingin menghapus listing ini", key=f"sure_{iid}")
            if st.button("Hapus listing", key=f"del_{iid}", disabled=not sure):
                try:
                    item_service.delete_item(iid, it.get("image_path"))
                    st.session_state["flash"] = "Listing dihapus."
                    st.rerun()
                except Exception as e:  # noqa: BLE001
                    st.error(friendly_error(e))
