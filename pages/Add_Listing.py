import streamlit as st

from config import ALLOWED_IMAGE_EXT, CONTACT_HINT, MAX_IMAGE_MB
from services import auth_service, item_service
from utils.helpers import CONDITION_LABEL, TYPE_LABEL, friendly_error
from utils.validators import validate_listing

user = auth_service.require_login()
st.title("➕ Tambah Listing")

categories = item_service.get_categories()
cat_map = {f"{c['icon']} {c['name']}": c["id"] for c in categories}

title = st.text_input("Nama barang *", max_chars=100)
photo = st.file_uploader(f"Foto barang (maks. {MAX_IMAGE_MB} MB, {', '.join(ALLOWED_IMAGE_EXT)})", type=list(ALLOWED_IMAGE_EXT))
if photo:
    st.image(photo, width=220)
description = st.text_area("Deskripsi *")
specs = st.text_area("Spesifikasi / catatan kondisi (opsional)")
c1, c2 = st.columns(2)
category = c1.selectbox("Kategori *", list(cat_map), index=None, placeholder="Pilih kategori")
condition = c2.selectbox("Kondisi *", list(CONDITION_LABEL), format_func=CONDITION_LABEL.get, index=1)
ltype = st.radio("Tipe transaksi *", list(TYPE_LABEL), format_func=TYPE_LABEL.get, horizontal=True)
sale_price = rent_price = None
p1, p2 = st.columns(2)
if ltype in ("SALE", "BOTH"):
    sale_price = p1.number_input("Harga jual (Rp) *", min_value=0, step=5000, value=0)
if ltype in ("RENT", "BOTH"):
    rent_price = p2.number_input("Tarif sewa per hari (Rp) *", min_value=0, step=1000, value=0)
contact = st.text_input("Kontak yang dapat dihubungi *", placeholder=CONTACT_HINT)
visibility = st.radio("Privasi kontak", ["AFTER_ACCEPT", "ALL_USERS"], horizontal=True,
                      format_func={"AFTER_ACCEPT": "Tampil setelah request diterima (disarankan)",
                                   "ALL_USERS": "Tampil ke semua pengguna yang login"}.get)

if st.button("Terbitkan listing", type="primary"):
    cat_id = cat_map.get(category)
    errors = validate_listing(title, description, cat_id, condition, ltype, sale_price, rent_price, contact)
    if errors:
        for e in errors:
            st.error(e)
        st.stop()
    path = None
    try:
        with st.spinner("Menyimpan listing…"):
            if photo:
                path = item_service.upload_image(user["id"], photo.name, photo.getvalue())
            data = {"category_id": cat_id, "title": title.strip(), "description": description.strip(),
                    "specifications": specs.strip() or None, "condition": condition, "listing_type": ltype,
                    "sale_price": sale_price if ltype in ("SALE", "BOTH") else None,
                    "rent_price_per_day": rent_price if ltype in ("RENT", "BOTH") else None,
                    "image_path": path, "contact_visibility": visibility}
            item_service.create_item(user["id"], data, contact)
        st.success("Listing berhasil diterbitkan! 🎉 Lihat di **My Listings** atau **Explore**.")
        st.balloons()
    except ValueError as e:          # validasi foto
        st.error(str(e))
    except Exception as e:  # noqa: BLE001
        item_service.delete_image(path)   # bersihkan foto yatim bila insert gagal
        st.error(friendly_error(e))
