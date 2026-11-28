-- Termômetro de viabilidade do calendário participativo.
-- Rode no Supabase: SQL Editor → New query → Run. Não altera a tabela "entries".
-- Guarda só (evento, opção): sem dados pessoais e sem texto livre.
create table if not exists public.viabilidade (
  id         uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  evento_id  text not null check (char_length(evento_id) between 1 and 80),
  opcao      text not null check (opcao in ('consigo','aula','trabalho','deslocamento'))
);

alter table public.viabilidade enable row level security;

-- O site só pode INSERIR. A leitura é feita pela view agregada abaixo.
drop policy if exists "insercao publica" on public.viabilidade;
create policy "insercao publica" on public.viabilidade for insert to anon with check (true);

create or replace view public.viabilidade_contagem as
  select evento_id, opcao, count(*)::int as n from public.viabilidade group by evento_id, opcao;

grant usage on schema public to anon;
grant insert on public.viabilidade to anon;
grant select on public.viabilidade_contagem to anon;
