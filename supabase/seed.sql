insert into public.organizations (id, name)
values ('00000000-0000-0000-0000-000000000001', 'Demo Cafe')
on conflict (id) do nothing;

insert into public.locations (id, org_id, name, timezone)
values (
  '00000000-0000-0000-0000-000000000011',
  '00000000-0000-0000-0000-000000000001',
  'Union Square',
  'America/New_York'
)
on conflict (id) do nothing;

insert into public.roles (id, org_id, name)
values
  ('00000000-0000-0000-0000-000000000021', '00000000-0000-0000-0000-000000000001', 'Cashier'),
  ('00000000-0000-0000-0000-000000000022', '00000000-0000-0000-0000-000000000001', 'Stock')
on conflict (id) do nothing;

insert into public.employees (id, org_id, location_id, full_name, email, is_active, max_hours_per_week)
values
  (
    '00000000-0000-0000-0000-000000000031',
    '00000000-0000-0000-0000-000000000001',
    '00000000-0000-0000-0000-000000000011',
    'Jordan Lee',
    'jordan@example.com',
    true,
    40
  ),
  (
    '00000000-0000-0000-0000-000000000032',
    '00000000-0000-0000-0000-000000000001',
    '00000000-0000-0000-0000-000000000011',
    'Avery Kim',
    'avery@example.com',
    true,
    32
  )
on conflict (id) do nothing;

insert into public.employee_roles (employee_id, role_id)
values
  ('00000000-0000-0000-0000-000000000031', '00000000-0000-0000-0000-000000000021'),
  ('00000000-0000-0000-0000-000000000032', '00000000-0000-0000-0000-000000000022')
on conflict do nothing;

insert into public.employee_availability (employee_id, day_of_week, start_time, end_time, preference)
values
  ('00000000-0000-0000-0000-000000000031', 0, '09:00', '17:00', 'preferred'),
  ('00000000-0000-0000-0000-000000000031', 1, '09:00', '17:00', 'preferred'),
  ('00000000-0000-0000-0000-000000000032', 0, '12:00', '20:00', 'available'),
  ('00000000-0000-0000-0000-000000000032', 1, '12:00', '20:00', 'available')
on conflict do nothing;

insert into public.coverage_targets (location_id, role_id, day_of_week, start_time, end_time, required_headcount)
values
  ('00000000-0000-0000-0000-000000000011', '00000000-0000-0000-0000-000000000021', 0, '09:00', '17:00', 1),
  ('00000000-0000-0000-0000-000000000011', '00000000-0000-0000-0000-000000000022', 0, '12:00', '20:00', 1)
on conflict do nothing;

insert into public.compliance_rules (location_id, rule_key, config)
values
  ('00000000-0000-0000-0000-000000000011', 'MIN_REST_HOURS', '{"hours": 10}'),
  ('00000000-0000-0000-0000-000000000011', 'MAX_HOURS_PER_WEEK', '{"hours": 40}'),
  ('00000000-0000-0000-0000-000000000011', 'MEAL_BREAK_AFTER_HOURS', '{"hours": 6}'),
  ('00000000-0000-0000-0000-000000000011', 'OVERLAPPING_SHIFTS', '{}')
on conflict (location_id, rule_key) do nothing;
