create table if not exists public.carnets (
  id uuid primary key references auth.users(id),
  titre text not null,
  cree_le timestamptz default now()
);
create table public.notes (
  id bigserial primary key,
  carnet uuid not null references public.carnets(id) on delete cascade,
  texte text not null,
  archivee boolean default false,
  constraint texte_len check (char_length(texte) > 0)
);
alter table public.notes enable row level security;
create policy "siennes" on public.notes for select using (carnet = auth.uid());
alter table public.notes add constraint fk_carnet foreign key (carnet) references public.carnets(id);
create or replace function public.archiver_note(nid bigint) returns void language plpgsql as $$
begin
  update public.notes set archivee = true where id = nid;
  insert into public.carnets (id, titre) select carnet, 'x' from public.notes where id = nid on conflict do nothing;
end;
$$;
