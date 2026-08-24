-- FitPragmatic: esquema base para la fase multiusuario.
-- Ejecutar en Supabase SQL Editor cuando se conecte el backend.

create table if not exists profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  display_name text,
  bio text default '',
  city text default '',
  xp integer default 0,
  title text default 'Miembro FitPragmatic',
  theme text default 'Estoico',
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists profile_settings (
  user_id uuid primary key references profiles(id) on delete cascade,
  settings jsonb not null default '{}'::jsonb
);

create table if not exists daily_quotes (
  user_id uuid references profiles(id) on delete cascade,
  quote_date date not null,
  quote_id text not null,
  mood text,
  primary key (user_id, quote_date)
);

create table if not exists groups (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  creator_id uuid references profiles(id) on delete set null,
  created_at timestamptz default now()
);

create table if not exists group_members (
  group_id uuid references groups(id) on delete cascade,
  user_id uuid references profiles(id) on delete cascade,
  points integer default 0,
  joined_at timestamptz default now(),
  primary key (group_id, user_id)
);

create table if not exists forum_topics (
  id uuid primary key default gen_random_uuid(),
  author_id uuid references profiles(id) on delete set null,
  title text not null,
  category text not null,
  content text not null,
  created_at timestamptz default now()
);

create table if not exists forum_comments (
  id uuid primary key default gen_random_uuid(),
  topic_id uuid references forum_topics(id) on delete cascade,
  author_id uuid references profiles(id) on delete set null,
  content text not null,
  created_at timestamptz default now()
);

-- Storage: crear un bucket llamado "avatars" desde Supabase Storage.
-- Activar Row Level Security antes de exponer datos en producción.


-- V10: perfil ampliado y soporte.
alter table profiles add column if not exists username text unique;
alter table profiles add column if not exists city text default '';
alter table profiles add column if not exists sport_main text default 'General';
alter table profiles add column if not exists interests jsonb not null default '[]'::jsonb;
alter table profiles add column if not exists is_public boolean not null default true;

create table if not exists support_tickets (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references profiles(id) on delete set null,
  category text not null,
  subject text not null,
  message text not null,
  contact_email text,
  status text not null default 'new',
  created_at timestamptz not null default now()
);
