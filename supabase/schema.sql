create table if not exists public.campaigns (
  id text primary key,
  name text not null,
  channel text not null check (channel in ('search', 'display', 'commerce', 'crm')),
  status text not null default 'active' check (status in ('active', 'paused', 'draft')),
  goal text not null default 'growth' check (goal in ('growth', 'profit', 'retention', 'awareness')),
  budget double precision not null,
  roas double precision not null,
  ctr double precision not null,
  margin double precision not null,
  audience_fit double precision not null check (audience_fit >= 0 and audience_fit <= 1)
);

create table if not exists public.recommendations (
  id text primary key,
  title text not null,
  category text not null,
  relevance double precision not null,
  margin double precision not null,
  inventory text not null check (inventory in ('high', 'medium', 'low'))
);

create table if not exists public.search_documents (
  id text primary key,
  title text not null,
  description text not null,
  keywords text[] not null default '{}',
  score double precision not null
);

create table if not exists public.recommendation_policies (
  id text primary key,
  prioritize_margin boolean not null default true,
  prioritize_relevance boolean not null default true,
  prioritize_inventory boolean not null default true,
  inventory_boost double precision not null default 0.2,
  margin_weight double precision not null default 0.3,
  relevance_weight double precision not null default 0.7
);

create table if not exists public.operation_logs (
  id text primary key,
  action text not null,
  entity text not null,
  entity_id text not null,
  summary text not null,
  created_at timestamptz not null
);

insert into public.campaigns (id, name, channel, status, goal, budget, roas, ctr, margin, audience_fit) values
  ('cmp-enterprise-search', 'Enterprise Search Acceleration', 'search', 'active', 'growth', 120000, 4.8, 0.078, 0.33, 0.92),
  ('cmp-retail-reco', 'Retail Recommendation Boost', 'commerce', 'active', 'profit', 95000, 5.4, 0.086, 0.37, 0.88),
  ('cmp-b2b-pipeline', 'B2B Pipeline Expansion', 'crm', 'paused', 'retention', 60000, 3.7, 0.051, 0.41, 0.79)
on conflict (id) do nothing;

insert into public.recommendations (id, title, category, relevance, margin, inventory) values
  ('rec-1', 'Dynamic product bundle', 'upsell', 0.95, 0.34, 'high'),
  ('rec-2', 'Premium plan upgrade', 'subscription', 0.89, 0.51, 'medium'),
  ('rec-3', 'Retention recovery offer', 'crm', 0.81, 0.28, 'high')
on conflict (id) do nothing;

insert into public.search_documents (id, title, description, keywords, score) values
  ('doc-1', 'Unified campaign orchestration', 'Coordinate ads, recommendations, and search ranking in one control plane.', array['ads','recommendation','search','orchestration','platform'], 0.93),
  ('doc-2', 'Hybrid deployment runtime', 'Deploy the same decision engine on cloud or on-prem with policy controls.', array['hybrid','cloud','on-prem','runtime','policy'], 0.90),
  ('doc-3', 'Real-time profitability optimizer', 'Balance user relevance with margin protection using online scoring.', array['real-time','optimizer','profitability','ai','ranking'], 0.96)
on conflict (id) do nothing;

insert into public.recommendation_policies (id, prioritize_margin, prioritize_relevance, prioritize_inventory, inventory_boost, margin_weight, relevance_weight) values
  ('default-policy', true, true, true, 0.2, 0.3, 0.7)
on conflict (id) do nothing;
