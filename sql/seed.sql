-- Seed kategori (wajib) + contoh listing (opsional; butuh minimal 1 user terdaftar).
insert into public.categories (name, icon) values
  ('Buku & Diktat','📚'), ('Elektronik','💻'), ('Perabot Kos','🛏️'), ('Alat Tulis & Praktikum','🧪'),
  ('Pakaian & Almamater','👕'), ('Olahraga & Hobi','⚽'), ('Kendaraan & Aksesori','🚲'), ('Lainnya','📦')
on conflict (name) do nothing;

do $$
declare v_owner uuid; v_id uuid;
begin
  select id into v_owner from public.users order by created_at limit 1;
  if v_owner is null then
    raise notice 'Belum ada user: contoh listing dilewati. Daftar dulu di aplikasi lalu jalankan ulang file ini.';
    return;
  end if;
  if exists (select 1 from public.items where owner_id = v_owner and title = 'Kalkulus Edisi 9 (Purcell)') then return; end if;

  insert into public.items (owner_id, category_id, title, description, specifications, condition, listing_type, sale_price)
  values (v_owner, (select id from categories where name='Buku & Diktat'), 'Kalkulus Edisi 9 (Purcell)',
          'Buku kalkulus bersih, ada sedikit stabilo di bab 3.', 'Penerbit Erlangga, 2007', 'GOOD', 'SALE', 85000)
  returning id into v_id;
  insert into public.item_contacts values (v_id, 'WA 0812-0000-0000 (contoh)');

  insert into public.items (owner_id, category_id, title, description, condition, listing_type, rent_price_per_day, sale_price)
  values (v_owner, (select id from categories where name='Elektronik'), 'Kalkulator Casio fx-991EX',
          'Untuk ujian atau praktikum. Baterai baru.', 'LIKE_NEW', 'BOTH', 5000, 150000)
  returning id into v_id;
  insert into public.item_contacts values (v_id, 'Line: contoh_user');

  insert into public.items (owner_id, category_id, title, description, condition, listing_type, contact_visibility)
  values (v_owner, (select id from categories where name='Alat Tulis & Praktikum'), 'Jas Lab Ukuran M',
          'Boleh dipinjam gratis, tolong dicuci sebelum dikembalikan.', 'GOOD', 'LEND', 'ALL_USERS')
  returning id into v_id;
  insert into public.item_contacts values (v_id, 'WA 0812-1111-1111 (contoh)');
end $$;
