-- =====================================================================
-- Row Level Security. Jalankan SETELAH schema.sql.
-- Perubahan status request/borrowing/items HANYA lewat fungsi RPC (schema.sql).
-- =====================================================================
alter table public.users         enable row level security;
alter table public.categories    enable row level security;
alter table public.items         enable row level security;
alter table public.item_contacts enable row level security;
alter table public.wishlist      enable row level security;
alter table public.requests      enable row level security;
alter table public.borrowings    enable row level security;

-- Bersihkan policy lama agar file ini aman dijalankan ulang (hanya tabel milik CampusCycle)
do $$ declare p record; begin
  for p in select schemaname, tablename, policyname from pg_policies
           where schemaname='public'
             and tablename in ('users','categories','items','item_contacts','wishlist','requests','borrowings') loop
    execute format('drop policy %I on %I.%I', p.policyname, p.schemaname, p.tablename);
  end loop; end $$;

-- users: nama & kampus terlihat publik (tanpa email/telepon); hanya diri sendiri yang bisa ubah
create policy users_select on public.users for select using (true);
create policy users_update_own on public.users for update to authenticated
  using (id = auth.uid()) with check (id = auth.uid());

create policy categories_select on public.categories for select using (true);

-- items: katalog publik; CRUD hanya pemilik
create policy items_select on public.items for select using (true);
create policy items_insert_own on public.items for insert to authenticated
  with check (owner_id = auth.uid() and status = 'AVAILABLE');
create policy items_update_own on public.items for update to authenticated
  using (owner_id = auth.uid()) with check (owner_id = auth.uid());
create policy items_delete_own on public.items for delete to authenticated
  using (owner_id = auth.uid()
         and not exists (select 1 from public.requests r
                         where r.item_id = items.id and r.status = 'ACCEPTED'));

-- item_contacts: pemilik; user login jika visibilitas ALL_USERS; atau pengaju yang request-nya diterima
create policy contacts_select on public.item_contacts for select to authenticated using (
  exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid())
  or exists (select 1 from public.items i where i.id = item_id and i.contact_visibility = 'ALL_USERS')
  or exists (select 1 from public.requests r where r.item_id = item_contacts.item_id
             and r.requester_id = auth.uid() and r.status in ('ACCEPTED','COMPLETED'))
);
create policy contacts_insert_owner on public.item_contacts for insert to authenticated
  with check (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()));
create policy contacts_update_owner on public.item_contacts for update to authenticated
  using (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()))
  with check (exists (select 1 from public.items i where i.id = item_id and i.owner_id = auth.uid()));

-- wishlist: pribadi
create policy wishlist_select_own on public.wishlist for select to authenticated using (user_id = auth.uid());
create policy wishlist_insert_own on public.wishlist for insert to authenticated with check (user_id = auth.uid());
create policy wishlist_delete_own on public.wishlist for delete to authenticated using (user_id = auth.uid());

-- requests & borrowings: hanya pihak terkait yang boleh MELIHAT; tidak ada policy tulis (lewat RPC)
create policy requests_select_parties on public.requests for select to authenticated
  using (requester_id = auth.uid() or owner_id = auth.uid());
create policy borrowings_select_parties on public.borrowings for select to authenticated
  using (borrower_id = auth.uid() or owner_id = auth.uid());

-- Hak akses tabel (RLS tetap berlaku di atasnya)
revoke all on public.requests, public.borrowings from anon, authenticated;
grant select on public.requests, public.borrowings to authenticated;
grant select on public.users, public.categories, public.items to anon, authenticated;
grant update (full_name, university, major, bio) on public.users to authenticated;
grant insert, update, delete on public.items to authenticated;
grant select, insert, update on public.item_contacts to authenticated;
grant select, insert, delete on public.wishlist to authenticated;
