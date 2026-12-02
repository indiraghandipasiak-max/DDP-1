# ♻️ CampusCycle

Marketplace mahasiswa untuk **jual-beli, sewa, dan pinjam** barang, dengan request transaksi terstruktur dan borrowing tracker.
Stack: Python · Streamlit · Supabase (PostgreSQL, Auth, Storage, RLS) · GitHub · Streamlit Community Cloud.

## Fitur
**Core:** Home, Explore (search, filter kategori, filter Beli/Sewa/Pinjam, sorting), detail barang, tambah listing + upload foto,
My Listings (edit/hapus milik sendiri), request beli/sewa/pinjam (terima/tolak/batal), Borrowing Tracker (deadline, OVERDUE, konfirmasi pengembalian).
**Secondary:** Login/Register (Supabase Auth), profil, wishlist, reminder jatuh tempo (banner in-app), barang serupa (kategori sama).
**Tidak diimplementasikan:** rating/review, chat, cart, notifikasi real-time/email (lihat `TEST_REPORT.md`).

## Struktur
```
app.py            entry point + navigasi        schema.sql   tabel, constraint, trigger, fungsi transaksi (RPC)
config.py         secrets & konstanta           sql/rls.sql  Row Level Security   sql/storage.sql  bucket+policy foto
pages/            halaman UI                    sql/seed.sql kategori + contoh data
components/       styles, navbar, kartu, filter, detail
services/         satu-satunya layer yang memanggil Supabase
utils/            validators, images, helpers (murni, mudah dites)      tests/  pytest + uji SQL
```

## Keputusan desain penting
- **Status transaksi diubah hanya lewat fungsi Postgres** (`create_request`, `respond_request`, `cancel_request`, `complete_sale`, `confirm_return`, `refresh_overdue`) yang atomic, memakai `FOR UPDATE`, dan memvalidasi kepemilikan. Tabel `requests`/`borrowings` tidak punya policy tulis dari client.
- **Anti transaksi ganda:** unique index (1 request ACCEPTED per barang; 1 PENDING per user per barang) + kunci baris. Saat satu request diterima, request PENDING lain pada barang itu otomatis REJECTED.
- **Tipe listing:** `SALE`, `RENT`, `BOTH`, dan `LEND` (pinjam gratis; ditambahkan agar tipe "Pinjam" punya padanan listing).
- **Privasi kontak:** kontak disimpan di tabel terpisah `item_contacts` + RLS: terlihat oleh pemilik, atau semua user login jika pemilik memilih `ALL_USERS`, atau pengaju yang request-nya diterima. Email tidak pernah ditampilkan.
- **Klien Supabase per sesi** (bukan `cache_resource`) agar sesi login tidak bocor antar pengguna.
- Foto: hanya jpg/png/webp ≤ 2 MB, diverifikasi dengan Pillow, EXIF dibuang, diubah ke JPEG ≤ 1280 px; bucket membatasi tipe/ukuran dan hanya boleh upload ke folder `<user_id>/`.
- Overdue dihitung saat halaman My Borrowings dibuka (`refresh_overdue`), tanpa cron.

## Setup Supabase (± 10 menit)
1. https://supabase.com → **New project**. Catat **Project URL** dan **anon public key** (Settings → API). **Jangan pakai `service_role`.**
2. **SQL Editor** → jalankan berurutan: `schema.sql` → `sql/rls.sql` → `sql/storage.sql` → `sql/seed.sql` (seed contoh listing baru terisi jika sudah ada user; jalankan ulang setelah mendaftar).
3. **Authentication → Providers → Email**: untuk demo/testing cepat matikan *Confirm email*; untuk produksi biarkan aktif (aplikasi sudah menangani pesan "cek email").
4. **Storage**: pastikan bucket `item-images` muncul (dibuat `sql/storage.sql`). Jika SQL storage ditolak di project kamu, buat bucket manual: nama `item-images`, **Public**, limit 2 MB, lalu jalankan ulang bagian policy.
5. **Authentication → URL Configuration**: isi Site URL dengan URL aplikasi setelah deploy.

## Jalankan lokal
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # isi URL & anon key
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Push ke GitHub (`secrets.toml` sudah di `.gitignore`; periksa `git status` sebelum commit).
2. https://share.streamlit.io → **New app** → pilih repo, branch, **Main file: `app.py`**.
3. **Advanced settings → Secrets**: tempel isi `secrets.toml.example` dengan nilai asli. Deploy.
4. Salin URL aplikasi ke Supabase → Authentication → URL Configuration.

## Testing
```bash
pip install -r requirements-dev.txt
pytest tests -q                          # unit test validator/gambar/helper + smoke test semua halaman
# Uji SQL (butuh PostgreSQL lokal; auth.* di-stub): lihat tests/test_sql_flow.sql
```
Batasan: sesi login hilang saat browser di-refresh (sifat Streamlit); pengguna cukup masuk lagi.
