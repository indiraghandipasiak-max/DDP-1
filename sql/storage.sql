-- Bucket foto barang (publik dibaca, upload hanya ke folder milik sendiri). Jalankan setelah rls.sql.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('item-images', 'item-images', true, 2097152, array['image/jpeg','image/png','image/webp'])
on conflict (id) do update set public = true, file_size_limit = 2097152,
  allowed_mime_types = array['image/jpeg','image/png','image/webp'];

drop policy if exists "item_images_insert_own" on storage.objects;
drop policy if exists "item_images_update_own" on storage.objects;
drop policy if exists "item_images_delete_own" on storage.objects;
-- Path file: <user_id>/<nama_file>
create policy "item_images_insert_own" on storage.objects for insert to authenticated
  with check (bucket_id = 'item-images' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "item_images_update_own" on storage.objects for update to authenticated
  using (bucket_id = 'item-images' and (storage.foldername(name))[1] = auth.uid()::text);
create policy "item_images_delete_own" on storage.objects for delete to authenticated
  using (bucket_id = 'item-images' and (storage.foldername(name))[1] = auth.uid()::text);
