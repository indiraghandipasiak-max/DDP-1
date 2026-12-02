# Test Report CampusCycle (diuji di sandbox tanpa akses ke project Supabase asli)

## Yang BENAR-BENAR diuji (otomatis, lulus)
| Area | Cara uji | Hasil |
|---|---|---|
| Validasi listing, tanggal, registrasi, foto (tipe, ukuran, file palsu, resize, strip EXIF→JPEG), helper | `pytest` (18 test) | Lulus |
| Seluruh halaman render tanpa exception (kondisi kosong & berisi data, tamu & login) | `pytest` + Streamlit AppTest + klien Supabase palsu (18 test) | Lulus |
| Validasi form Add Listing memblokir submit kosong; owner melihat tombol Terima; banner overdue; tombol konfirmasi pengembalian | AppTest | Lulus |
| `streamlit run app.py` start & `/_stcore/health` = 200; tanpa secrets menampilkan panduan setup (bukan crash) | Server nyata | Lulus |
| **Database (PostgreSQL 16 nyata, auth di-stub)**: profil otomatis, constraint harga/tipe, RLS (user lain tak bisa edit/hapus/lihat request), status item tak bisa diubah manual, request ganda ditolak, tipe/tanggal tidak valid ditolak, accept → request lain auto-REJECTED + item ON_LOAN + borrowing, accept ulang ditolak, non-pemilik tak bisa accept/konfirmasi, cancel hanya PENDING, OVERDUE via `refresh_overdue`, konfirmasi pengembalian → RETURNED/COMPLETED/AVAILABLE, alur BUY (RESERVED → SOLD), privasi kontak, anon tak bisa panggil RPC/baca requests | `tests/test_sql_flow.sql` (23 skenario) | Semua sesuai ekspektasi |

## Yang BELUM teruji (butuh akun/kredensial/perangkat kamu)
- Koneksi nyata ke Supabase (Auth sign-up/sign-in via SDK, PostgREST embed `users!requests_requester_id_fkey`, upload Storage nyata). Kode mengikuti API supabase-py 2.x, tetapi belum dijalankan terhadap project asli.
- `sql/storage.sql` hanya bisa diuji di Supabase (skema `storage` tidak ada di Postgres lokal).
- Deployment ke Streamlit Cloud dan uji dua perangkat (test #16). **Aplikasi belum online.**
- Tampilan visual di browser/ponsel (CSS ditulis, belum diperiksa visual); logo `assets/logo.png` tidak dibuat (branding memakai emoji ♻️).

## Status fitur
Selesai: semua Core A1–A7, login/register, profil, wishlist, reminder in-app, barang serupa.
Belum: rating & review, chat, cart, notifikasi email/real-time, multi-foto (`item_images`), unit test untuk service layer terhadap Supabase asli.

## Tindakan yang perlu kamu lakukan
1. Buat project Supabase + jalankan 4 file SQL (lihat README). 2. Isi secrets lokal, jalankan `streamlit run app.py`, lakukan checklist manual: daftar 2 akun (dua browser/perangkat), buat listing berfoto, request → terima → konfirmasi pengembalian.
3. Push ke GitHub dan deploy di Streamlit Cloud. 4. Laporkan error apa pun yang muncul; kemungkinan penyesuaian kecil ada di nama kolom embed/SDK.
