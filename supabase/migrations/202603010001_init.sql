create extension if not exists "pgcrypto";

create table if not exists public.organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.org_members (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references public.organizations(id) on delete cascade,
  user_id uuid not null,
  role text not null check (role in ('owner', 'admin', 'manager')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (org_id, user_id)
);

create table if not exists public.locations (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references public.organizations(id) on delete cascade,
  name text not null,
  timezone text not null default 'America/New_York',
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.roles (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references public.organizations(id) on delete cascade,
  name text not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (org_id, name)
);

create table if not exists public.employees (
  id uuid primary key default gen_random_uuid(),
  org_id uuid not null references public.organizations(id) on delete cascade,
  location_id uuid not null references public.locations(id) on delete cascade,
  full_name text not null,
  email text,
  phone text,
  is_active boolean not null default true,
  max_hours_per_week integer,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.employee_roles (
  id uuid primary key default gen_random_uuid(),
  employee_id uuid not null references public.employees(id) on delete cascade,
  role_id uuid not null references public.roles(id) on delete cascade,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (employee_id, role_id)
);

create table if not exists public.employee_availability (
  id uuid primary key default gen_random_uuid(),
  employee_id uuid not null references public.employees(id) on delete cascade,
  day_of_week integer not null check (day_of_week between 0 and 6),
  start_time time not null,
  end_time time not null,
  preference text not null check (preference in ('available', 'preferred', 'unavailable')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.scheduling_weeks (
  id uuid primary key default gen_random_uuid(),
  location_id uuid not null references public.locations(id) on delete cascade,
  week_start date not null,
  status text not null default 'draft' check (status in ('draft', 'published')),
  created_by uuid not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (location_id, week_start)
);

create table if not exists public.shifts (
  id uuid primary key default gen_random_uuid(),
  week_id uuid not null references public.scheduling_weeks(id) on delete cascade,
  role_id uuid not null references public.roles(id),
  employee_id uuid references public.employees(id),
  start_dt timestamptz not null,
  end_dt timestamptz not null,
  notes text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.coverage_targets (
  id uuid primary key default gen_random_uuid(),
  location_id uuid not null references public.locations(id) on delete cascade,
  role_id uuid not null references public.roles(id) on delete cascade,
  day_of_week integer not null check (day_of_week between 0 and 6),
  start_time time not null,
  end_time time not null,
  required_headcount integer not null check (required_headcount > 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table if not exists public.compliance_rules (
  id uuid primary key default gen_random_uuid(),
  location_id uuid not null references public.locations(id) on delete cascade,
  rule_key text not null,
  config jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (location_id, rule_key)
);

create table if not exists public.violations (
  id uuid primary key default gen_random_uuid(),
  week_id uuid not null references public.scheduling_weeks(id) on delete cascade,
  severity text not null check (severity in ('error', 'warning')),
  rule_key text not null,
  employee_id uuid references public.employees(id),
  shift_ids uuid[] not null default '{}',
  message text not null,
  details jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

alter table public.organizations enable row level security;
alter table public.org_members enable row level security;
alter table public.locations enable row level security;
alter table public.roles enable row level security;
alter table public.employees enable row level security;
alter table public.employee_roles enable row level security;
alter table public.employee_availability enable row level security;
alter table public.scheduling_weeks enable row level security;
alter table public.shifts enable row level security;
alter table public.coverage_targets enable row level security;
alter table public.compliance_rules enable row level security;
alter table public.violations enable row level security;

create or replace function public.is_org_member(target_org_id uuid)
returns boolean
language sql
stable
as $$
  select exists (
    select 1
    from public.org_members om
    where om.org_id = target_org_id
      and om.user_id = auth.uid()
  );
$$;

create policy "org members can read organizations"
on public.organizations
for select
using (public.is_org_member(id));

create policy "org members can manage locations"
on public.locations
for all
using (public.is_org_member(org_id))
with check (public.is_org_member(org_id));

create policy "org members can manage roles"
on public.roles
for all
using (public.is_org_member(org_id))
with check (public.is_org_member(org_id));

create policy "org members can manage employees"
on public.employees
for all
using (public.is_org_member(org_id))
with check (public.is_org_member(org_id));

create policy "org members can manage org members"
on public.org_members
for all
using (public.is_org_member(org_id))
with check (public.is_org_member(org_id));

create policy "org members can manage employee roles"
on public.employee_roles
for all
using (
  exists (
    select 1
    from public.employees e
    where e.id = employee_id
      and public.is_org_member(e.org_id)
  )
)
with check (
  exists (
    select 1
    from public.employees e
    where e.id = employee_id
      and public.is_org_member(e.org_id)
  )
);

create policy "org members can manage employee availability"
on public.employee_availability
for all
using (
  exists (
    select 1
    from public.employees e
    where e.id = employee_id
      and public.is_org_member(e.org_id)
  )
)
with check (
  exists (
    select 1
    from public.employees e
    where e.id = employee_id
      and public.is_org_member(e.org_id)
  )
);

create policy "org members can manage scheduling weeks"
on public.scheduling_weeks
for all
using (
  exists (
    select 1
    from public.locations l
    where l.id = location_id
      and public.is_org_member(l.org_id)
  )
)
with check (
  exists (
    select 1
    from public.locations l
    where l.id = location_id
      and public.is_org_member(l.org_id)
  )
);

create policy "org members can manage shifts"
on public.shifts
for all
using (
  exists (
    select 1
    from public.scheduling_weeks sw
    join public.locations l on l.id = sw.location_id
    where sw.id = week_id
      and public.is_org_member(l.org_id)
  )
)
with check (
  exists (
    select 1
    from public.scheduling_weeks sw
    join public.locations l on l.id = sw.location_id
    where sw.id = week_id
      and public.is_org_member(l.org_id)
  )
);

create policy "org members can manage coverage targets"
on public.coverage_targets
for all
using (
  exists (
    select 1
    from public.locations l
    where l.id = location_id
      and public.is_org_member(l.org_id)
  )
)
with check (
  exists (
    select 1
    from public.locations l
    where l.id = location_id
      and public.is_org_member(l.org_id)
  )
);

create policy "org members can manage compliance rules"
on public.compliance_rules
for all
using (
  exists (
    select 1
    from public.locations l
    where l.id = location_id
      and public.is_org_member(l.org_id)
  )
)
with check (
  exists (
    select 1
    from public.locations l
    where l.id = location_id
      and public.is_org_member(l.org_id)
  )
);

create policy "org members can read violations"
on public.violations
for all
using (
  exists (
    select 1
    from public.scheduling_weeks sw
    join public.locations l on l.id = sw.location_id
    where sw.id = week_id
      and public.is_org_member(l.org_id)
  )
)
with check (
  exists (
    select 1
    from public.scheduling_weeks sw
    join public.locations l on l.id = sw.location_id
    where sw.id = week_id
      and public.is_org_member(l.org_id)
  )
);
