-- Run this once in your Supabase project: SQL Editor > New query > paste > Run.
-- One table holds all tracker progress. Each row belongs to one signed-in user,
-- and row level security means people can only ever read or change their own rows.

create table if not exists public.docs (
  user_id    uuid        not null default auth.uid() references auth.users (id) on delete cascade,
  key        text        not null,
  body       jsonb       not null,
  updated_at timestamptz not null default now(),
  primary key (user_id, key)
);

alter table public.docs enable row level security;

create policy "Read own docs"   on public.docs for select to authenticated using ((select auth.uid()) = user_id);
create policy "Insert own docs" on public.docs for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "Update own docs" on public.docs for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "Delete own docs" on public.docs for delete to authenticated using ((select auth.uid()) = user_id);

-- Newer Supabase projects don't give signed-in users access to new tables by default.
-- Without this you'll see "permission denied for table docs". RLS above still limits
-- each person to their own rows.
grant usage on schema public to authenticated;
grant select, insert, update, delete on table public.docs to authenticated;
