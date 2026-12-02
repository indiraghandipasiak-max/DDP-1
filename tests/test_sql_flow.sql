-- Uji alur database (jalankan di Postgres dengan stub auth; lihat README bagian Testing)
\set QUIET on
\pset tuples_only on
insert into auth.users (id,email,raw_user_meta_data) values
 ('a0000000-0000-0000-0000-00000000000a','a@x.id','{"full_name":"Alya","university":"UI"}'),
 ('b0000000-0000-0000-0000-00000000000b','b@x.id','{"full_name":"Budi"}'),
 ('c0000000-0000-0000-0000-00000000000c','c@x.id','{}');
\i sql/seed.sql
\echo '--- T1 profil otomatis dibuat (expect 3):'
select count(*) from public.users;

set role authenticated; select set_config('request.jwt.claim.sub','a0000000-0000-0000-0000-00000000000a',false);
\echo '--- T2 A membuat listing LEND + SALE:'
insert into items (id,owner_id,category_id,title,description,condition,listing_type,sale_price) values
 ('11111111-1111-1111-1111-111111111111','a0000000-0000-0000-0000-00000000000a',1,'Buku Fisika','bagus','GOOD','SALE',50000);
insert into items (id,owner_id,category_id,title,description,condition,listing_type,rent_price_per_day,sale_price) values
 ('22222222-2222-2222-2222-222222222222','a0000000-0000-0000-0000-00000000000a',2,'Kalkulator','ok','GOOD','BOTH',5000,100000);
insert into items (id,owner_id,category_id,title,description,condition,listing_type) values
 ('33333333-3333-3333-3333-333333333333','a0000000-0000-0000-0000-00000000000a',4,'Jas Lab','ok','GOOD','LEND');
insert into item_contacts values ('11111111-1111-1111-1111-111111111111','WA 0811');
\echo '--- T3 NEGATIF: harga negatif / SALE tanpa harga / insert atas nama orang lain (expect 3 ERROR):'
insert into items (owner_id,category_id,title,description,condition,listing_type,sale_price) values ('a0000000-0000-0000-0000-00000000000a',1,'abc','x','GOOD','SALE',-5);
insert into items (owner_id,category_id,title,description,condition,listing_type) values ('a0000000-0000-0000-0000-00000000000a',1,'abc','x','GOOD','SALE');
insert into items (owner_id,category_id,title,description,condition,listing_type) values ('b0000000-0000-0000-0000-00000000000b',1,'abc','x','GOOD','LEND');
\echo '--- T4 NEGATIF: A ubah status item langsung (expect ERROR):'
update items set status='SOLD' where id='11111111-1111-1111-1111-111111111111';

select set_config('request.jwt.claim.sub','b0000000-0000-0000-0000-00000000000b',false);
\echo '--- T5 NEGATIF: B edit/hapus item milik A (expect 0 rows affected: UPDATE 0 / DELETE 0):'
\set QUIET off
update items set title='hacked' where id='11111111-1111-1111-1111-111111111111';
delete from items where id='11111111-1111-1111-1111-111111111111';
\set QUIET on
\echo '--- T6 kontak item 1 tersembunyi bagi B sebelum diterima (expect 1 = hanya kontak seed berstatus ALL_USERS, bukan item1):'
select count(*) from item_contacts;
\echo '--- T7 B request BUY item1 + request ganda (expect 1 ok, 1 ERROR duplikat pending):'
select create_request('11111111-1111-1111-1111-111111111111','BUY','halo');
select create_request('11111111-1111-1111-1111-111111111111','BUY','lagi');
\echo '--- T8 NEGATIF: tipe tidak sesuai (RENT ke item SALE), tanggal lampau, due<=start (expect 3 ERROR):'
select create_request('11111111-1111-1111-1111-111111111111','RENT',null,current_date,current_date+2);
select create_request('22222222-2222-2222-2222-222222222222','RENT',null,current_date-1,current_date+2);
select create_request('22222222-2222-2222-2222-222222222222','RENT',null,current_date+3,current_date+3);
\echo '--- T9 B request RENT item2 3 hari (agreed_price expect 15000) & BORROW item3:'
select create_request('22222222-2222-2222-2222-222222222222','RENT','pinjam',current_date,current_date+3) \gset
select create_request('33333333-3333-3333-3333-333333333333','BORROW',null,current_date,current_date+1) \gset
select agreed_price from requests where request_type='RENT';

select set_config('request.jwt.claim.sub','c0000000-0000-0000-0000-00000000000c',false);
\echo '--- T10 C juga request item2 (pending ganda dari user lain boleh) lalu NEGATIF: C accept request B (expect ERROR):'
select create_request('22222222-2222-2222-2222-222222222222','RENT',null,current_date,current_date+5);
select respond_request((select id from requests where requester_id='b0000000-0000-0000-0000-00000000000b' and request_type='RENT'),true);
\echo '--- T10b C tidak bisa melihat request orang lain (expect 1: hanya request miliknya):'
select count(*) from requests;

select set_config('request.jwt.claim.sub','a0000000-0000-0000-0000-00000000000a',false);
\echo '--- T11 A lihat request masuk (expect 4):'
select count(*) from requests;
\echo '--- T12 A accept request RENT B -> request C otomatis REJECTED, item2 ON_LOAN, borrowing dibuat:'
select respond_request((select id from requests where requester_id='b0000000-0000-0000-0000-00000000000b' and request_type='RENT'),true);
select r.status||' / '||(select status from requests where requester_id='c0000000-0000-0000-0000-00000000000c') from requests r where r.requester_id='b0000000-0000-0000-0000-00000000000b' and r.request_type='RENT';
select status from items where id='22222222-2222-2222-2222-222222222222';
select status from borrowings;
\echo '--- T13 NEGATIF: accept ulang request sama / request C yg sudah REJECTED (expect 2 ERROR):'
select respond_request((select id from requests where requester_id='b0000000-0000-0000-0000-00000000000b' and request_type='RENT'),true);
select respond_request((select id from requests where requester_id='c0000000-0000-0000-0000-00000000000c'),true);

select set_config('request.jwt.claim.sub','b0000000-0000-0000-0000-00000000000b',false);
\echo '--- T14 NEGATIF: peminjam B konfirmasi pengembalian sendiri (expect ERROR):'
select confirm_return((select id from borrowings));
\echo '--- T15 kontak item1 masih tersembunyi (0), item2 kontak belum ada; B batalkan request BUY pending:'
select cancel_request((select id from requests where request_type='BUY'));
select status from requests where request_type='BUY';
\echo '--- T16 NEGATIF: B cancel request yang sudah ACCEPTED (expect ERROR):'
select cancel_request((select id from requests where request_type='RENT'));

\echo '--- T17 overdue: geser due_date ke masa lalu (sebagai superuser) lalu refresh_overdue (expect 1, status OVERDUE):'
reset role;
alter table borrowings disable trigger user;
update borrowings set start_date=current_date-10, due_date=current_date-2;
alter table borrowings enable trigger user;
set role authenticated; select set_config('request.jwt.claim.sub','b0000000-0000-0000-0000-00000000000b',false);
select refresh_overdue();
select status from borrowings;

select set_config('request.jwt.claim.sub','a0000000-0000-0000-0000-00000000000a',false);
\echo '--- T18 A hapus item ON_LOAN? (bukan ACCEPTED-request-blocking? item2 punya ACCEPTED -> expect DELETE 0):'
\set QUIET off
delete from items where id='22222222-2222-2222-2222-222222222222';
\set QUIET on
\echo '--- T19 A konfirmasi pengembalian -> borrowing RETURNED, request COMPLETED, item AVAILABLE:'
select confirm_return((select id from borrowings));
select (select status from borrowings)||' / '||(select status from requests where request_type='RENT' and requester_id='b0000000-0000-0000-0000-00000000000b')||' / '||(select status from items where id='22222222-2222-2222-2222-222222222222');
\echo '--- T20 NEGATIF: konfirmasi ulang (expect ERROR):'
select confirm_return((select id from borrowings));
\echo '--- T21 alur BUY: B request ulang item1, A accept -> RESERVED, A complete_sale -> SOLD, kontak item1 terbuka utk B (expect 2):'
select set_config('request.jwt.claim.sub','b0000000-0000-0000-0000-00000000000b',false);
select create_request('11111111-1111-1111-1111-111111111111','BUY',null);
select set_config('request.jwt.claim.sub','a0000000-0000-0000-0000-00000000000a',false);
select respond_request((select id from requests where request_type='BUY' and status='PENDING'),true);
select status from items where id='11111111-1111-1111-1111-111111111111';
select complete_sale((select id from requests where request_type='BUY' and status='ACCEPTED'));
select status from items where id='11111111-1111-1111-1111-111111111111';
select set_config('request.jwt.claim.sub','b0000000-0000-0000-0000-00000000000b',false);
select count(*) from item_contacts;
\echo '--- T22 NEGATIF: B request barang SOLD / anon tidak bisa memanggil RPC (expect 2 ERROR):'
select create_request('11111111-1111-1111-1111-111111111111','BUY',null);
reset role; set role anon; select refresh_overdue();
\echo '--- T23 anon bisa baca katalog (expect >0) tapi tidak bisa baca requests (expect ERROR permission denied):'
select count(*)>0 from items;
select count(*) from requests;
