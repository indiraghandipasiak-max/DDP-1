-- =====================================================================
-- CampusCycle - schema.sql
-- Jalankan PERTAMA di Supabase Dashboard > SQL Editor.
-- Urutan: schema.sql -> sql/rls.sql -> sql/storage.sql -> sql/seed.sql
-- =====================================================================

-- ---------- TABEL ----------
create table if not exists public.users (
  id          uuid primary key references auth.users(id) on delete cascade,
  full_name   text not null check (char_length(trim(full_name)) between 1 and 80),
  university  text,
  major       text,
  bio         text check (char_length(bio) <= 500),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now()
);

create table if not exists public.categories (
  id         serial primary key,
  name       text not null unique,
  icon       text not null default '📦',
  created_at timestamptz not null default now()
);

create table if not exists public.items (
  id                 uuid primary key default gen_random_uuid(),
  owner_id           uuid not null references public.users(id) on delete cascade,
  category_id        int  not null references public.categories(id),
  title              text not null check (char_length(trim(title)) between 3 and 100),
  description        text not null check (char_length(trim(description)) > 0),
  specifications     text,
  condition          text not null check (condition in ('NEW','LIKE_NEW','GOOD','FAIR')),
  -- SALE=dijual, RENT=disewakan, BOTH=dijual & disewakan, LEND=dipinjamkan gratis
  listing_type       text not null check (listing_type in ('SALE','RENT','BOTH','LEND')),
  sale_price         numeric(12,2) check (sale_price >= 0),
  rent_price_per_day numeric(12,2) check (rent_price_per_day >= 0),
  image_path         text,
  status             text not null default 'AVAILABLE'
                       check (status in ('AVAILABLE','RESERVED','ON_LOAN','SOLD')),
  contact_visibility text not null default 'AFTER_ACCEPT'
                       check (contact_visibility in ('ALL_USERS','AFTER_ACCEPT')),
  created_at         timestamptz not null default now(),
  updated_at         timestamptz not null default now(),
  constraint items_price_matches_type check (
       (listing_type = 'SALE' and sale_price is not null)
    or (listing_type = 'RENT' and rent_price_per_day is not null)
    or (listing_type = 'BOTH' and sale_price is not null and rent_price_per_day is not null)
    or (listing_type = 'LEND')
  )
);

-- Kontak dipisah dari items supaya bisa dilindungi RLS (privasi).
create table if not exists public.item_contacts (
  item_id uuid primary key references public.items(id) on delete cascade,
  contact text not null check (char_length(trim(contact)) > 0)
);

create table if not exists public.wishlist (
  user_id    uuid not null references public.users(id) on delete cascade,
  item_id    uuid not null references public.items(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, item_id)
);

create table if not exists public.requests (
  id           uuid primary key default gen_random_uuid(),
  item_id      uuid not null references public.items(id) on delete cascade,
  requester_id uuid not null references public.users(id) on delete cascade,
  owner_id     uuid not null references public.users(id) on delete cascade,
  request_type text not null check (request_type in ('BUY','RENT','BORROW')),
  status       text not null default 'PENDING'
                 check (status in ('PENDING','ACCEPTED','REJECTED','CANCELLED','COMPLETED')),
  message      text check (char_length(message) <= 500),
  start_date   date,
  due_date     date,
  agreed_price numeric(12,2) check (agreed_price >= 0),
  created_at   timestamptz not null default now(),
  updated_at   timestamptz not null default now(),
  constraint requests_not_self check (requester_id <> owner_id),
  constraint requests_dates check (
    (request_type = 'BUY' and start_date is null and due_date is null)
    or (request_type in ('RENT','BORROW') and start_date is not null and due_date > start_date)
  )
);
-- Satu user hanya boleh punya 1 request PENDING per barang.
create unique index if not exists uq_requests_one_pending_per_user
  on public.requests (item_id, requester_id) where status = 'PENDING';
-- Satu barang hanya boleh punya 1 request ACCEPTED aktif (anti transaksi ganda).
create unique index if not exists uq_requests_one_accepted_per_item
  on public.requests (item_id) where status = 'ACCEPTED';

create table if not exists public.borrowings (
  id          uuid primary key default gen_random_uuid(),
  request_id  uuid not null unique references public.requests(id) on delete cascade,
  item_id     uuid not null references public.items(id) on delete cascade,
  borrower_id uuid not null references public.users(id) on delete cascade,
  owner_id    uuid not null references public.users(id) on delete cascade,
  start_date  date not null,
  due_date    date not null,
  returned_at timestamptz,
  status      text not null default 'ONGOING' check (status in ('ONGOING','OVERDUE','RETURNED')),
  created_at  timestamptz not null default now(),
  updated_at  timestamptz not null default now(),
  check (due_date > start_date)
);

create index if not exists idx_items_status_created on public.items (status, created_at desc);
create index if not exists idx_items_owner     on public.items (owner_id);
create index if not exists idx_items_category  on public.items (category_id);
create index if not exists idx_requests_owner     on public.requests (owner_id, status);
create index if not exists idx_requests_requester on public.requests (requester_id, status);
create index if not exists idx_borrowings_borrower on public.borrowings (borrower_id, status);
create index if not exists idx_borrowings_owner    on public.borrowings (owner_id, status);

-- ---------- TRIGGER ----------
create or replace function public.set_updated_at() returns trigger
language plpgsql as $$ begin new.updated_at = now(); return new; end $$;

do $$ declare t text; begin
  foreach t in array array['users','items','requests','borrowings'] loop
    execute format('drop trigger if exists trg_%1$s_updated on public.%1$s', t);
    execute format('create trigger trg_%1$s_updated before update on public.%1$s
                    for each row execute function public.set_updated_at()', t);
  end loop;
end $$;

-- Profil otomatis dibuat saat user mendaftar via Supabase Auth.
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.users (id, full_name, university)
  values (new.id,
          coalesce(nullif(trim(new.raw_user_meta_data->>'full_name'), ''), split_part(new.email, '@', 1)),
          nullif(trim(new.raw_user_meta_data->>'university'), ''));
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Status barang hanya boleh diubah lewat fungsi RPC di bawah (bukan manual dari client).
create or replace function public.guard_item_status() returns trigger
language plpgsql as $$
begin
  if new.status is distinct from old.status
     and coalesce(current_setting('campuscycle.rpc', true), '') <> 'on' then
    raise exception 'Status barang tidak boleh diubah langsung';
  end if;
  return new;
end $$;
drop trigger if exists trg_items_guard_status on public.items;
create trigger trg_items_guard_status before update on public.items
  for each row execute function public.guard_item_status();

-- ---------- FUNGSI TRANSAKSI (atomic, security definer) ----------
create or replace function public.create_request(
  p_item_id uuid, p_type text, p_message text default null,
  p_start date default null, p_due date default null) returns uuid
language plpgsql security definer set search_path = public as $$
declare it items; v_uid uuid := auth.uid(); v_id uuid; v_price numeric;
begin
  if v_uid is null then raise exception 'Silakan login terlebih dahulu'; end if;
  select * into it from items where id = p_item_id for update;
  if not found then raise exception 'Barang tidak ditemukan'; end if;
  if it.owner_id = v_uid then raise exception 'Tidak dapat mengajukan request ke barang sendiri'; end if;
  if it.status <> 'AVAILABLE' then raise exception 'Barang sedang tidak tersedia'; end if;
  if not ((p_type = 'BUY'    and it.listing_type in ('SALE','BOTH'))
       or (p_type = 'RENT'   and it.listing_type in ('RENT','BOTH'))
       or (p_type = 'BORROW' and it.listing_type = 'LEND')) then
    raise exception 'Tipe request tidak sesuai dengan tipe listing';
  end if;
  if p_type = 'BUY' then
    v_price := it.sale_price; p_start := null; p_due := null;
  else
    if p_start is null or p_due is null then raise exception 'Tanggal mulai dan jatuh tempo wajib diisi'; end if;
    if p_start < current_date then raise exception 'Tanggal mulai tidak boleh di masa lalu'; end if;
    if p_due <= p_start then raise exception 'Jatuh tempo harus setelah tanggal mulai'; end if;
    v_price := case when p_type = 'RENT' then it.rent_price_per_day * (p_due - p_start) else 0 end;
  end if;
  insert into requests (item_id, requester_id, owner_id, request_type, message, start_date, due_date, agreed_price)
  values (p_item_id, v_uid, it.owner_id, p_type, nullif(trim(p_message), ''), p_start, p_due, v_price)
  returning id into v_id;
  return v_id;
end $$;

create or replace function public.respond_request(p_request_id uuid, p_accept boolean) returns void
language plpgsql security definer set search_path = public as $$
declare r requests; it items;
begin
  select * into r from requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  if r.owner_id is distinct from auth.uid() then raise exception 'Hanya pemilik barang yang dapat merespons request'; end if;
  if r.status <> 'PENDING' then raise exception 'Request sudah diproses (status: %)', r.status; end if;
  if not p_accept then
    update requests set status = 'REJECTED' where id = r.id; return;
  end if;
  select * into it from items where id = r.item_id for update;   -- kunci barang: cegah double-accept
  if it.status <> 'AVAILABLE' then raise exception 'Barang sudah tidak tersedia'; end if;
  perform set_config('campuscycle.rpc', 'on', true);
  update requests set status = 'ACCEPTED' where id = r.id;
  if r.request_type = 'BUY' then
    update items set status = 'RESERVED' where id = it.id;
  else
    update items set status = 'ON_LOAN' where id = it.id;
    insert into borrowings (request_id, item_id, borrower_id, owner_id, start_date, due_date,
                            status)
    values (r.id, it.id, r.requester_id, r.owner_id, r.start_date, r.due_date,
            case when r.due_date < current_date then 'OVERDUE' else 'ONGOING' end);
  end if;
  update requests set status = 'REJECTED'
   where item_id = it.id and status = 'PENDING' and id <> r.id;
end $$;

create or replace function public.cancel_request(p_request_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r requests;
begin
  select * into r from requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  if r.requester_id is distinct from auth.uid() then raise exception 'Hanya pengaju yang dapat membatalkan request'; end if;
  if r.status <> 'PENDING' then raise exception 'Hanya request PENDING yang dapat dibatalkan'; end if;
  update requests set status = 'CANCELLED' where id = r.id;
end $$;

create or replace function public.complete_sale(p_request_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare r requests;
begin
  select * into r from requests where id = p_request_id for update;
  if not found then raise exception 'Request tidak ditemukan'; end if;
  if r.owner_id is distinct from auth.uid() then raise exception 'Hanya pemilik barang yang dapat menyelesaikan transaksi'; end if;
  if r.request_type <> 'BUY' or r.status <> 'ACCEPTED' then raise exception 'Hanya request pembelian berstatus ACCEPTED yang dapat diselesaikan'; end if;
  perform set_config('campuscycle.rpc', 'on', true);
  update requests set status = 'COMPLETED' where id = r.id;
  update items set status = 'SOLD' where id = r.item_id;
end $$;

create or replace function public.confirm_return(p_borrowing_id uuid) returns void
language plpgsql security definer set search_path = public as $$
declare b borrowings;
begin
  select * into b from borrowings where id = p_borrowing_id for update;
  if not found then raise exception 'Data peminjaman tidak ditemukan'; end if;
  if b.owner_id is distinct from auth.uid() then raise exception 'Hanya pemilik barang yang dapat mengonfirmasi pengembalian'; end if;
  if b.status = 'RETURNED' then raise exception 'Barang sudah dikonfirmasi dikembalikan'; end if;
  perform set_config('campuscycle.rpc', 'on', true);
  update borrowings set status = 'RETURNED', returned_at = now() where id = b.id;
  update requests set status = 'COMPLETED' where id = b.request_id;
  update items set status = 'AVAILABLE' where id = b.item_id;
end $$;

-- Menandai peminjaman yang lewat jatuh tempo sebagai OVERDUE (idempotent, aman dipanggil kapan saja).
create or replace function public.refresh_overdue() returns int
language plpgsql security definer set search_path = public as $$
declare n int;
begin
  update borrowings set status = 'OVERDUE'
   where status = 'ONGOING' and due_date < current_date;
  get diagnostics n = row_count;
  return n;
end $$;

revoke all on function public.create_request(uuid,text,text,date,date), public.respond_request(uuid,boolean),
  public.cancel_request(uuid), public.complete_sale(uuid), public.confirm_return(uuid),
  public.refresh_overdue() from public, anon;
grant execute on function public.create_request(uuid,text,text,date,date), public.respond_request(uuid,boolean),
  public.cancel_request(uuid), public.complete_sale(uuid), public.confirm_return(uuid),
  public.refresh_overdue() to authenticated;
