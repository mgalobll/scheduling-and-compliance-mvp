# Shift Scheduling + Labor Compliance Optimizer

Monorepo MVP for a shift scheduling and labor compliance tool for US SMBs.

## Apps

- `apps/web`: React + TypeScript frontend
- `apps/api`: FastAPI backend
- `packages/shared`: shared TypeScript schemas/types
- `supabase`: SQL migrations and seed data

## Local development

### Web

```bash
cd apps/web
npm install
npm run dev
```

### API

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

## Environment

Copy:

- `apps/web/.env.example` to `apps/web/.env`
- `apps/api/.env.example` to `apps/api/.env`

## Tests

### API

```bash
cd apps/api
pytest
```

### Web

```bash
cd apps/web
npm test
```

## Supabase

- Apply migrations from [`supabase/migrations/202603010001_init.sql`](/Users/lukamgaloblishvili/Desktop/Startups/scheduling-and-compliance-mvp/supabase/migrations/202603010001_init.sql)
- Load demo data from [`supabase/seed.sql`](/Users/lukamgaloblishvili/Desktop/Startups/scheduling-and-compliance-mvp/supabase/seed.sql)

## Notes

- Compliance rules are configurable policy checks, not legal advice.
- Backend expects a Postgres-compatible `DATABASE_URL`.
- Supabase JWT verification uses your Supabase project URL and JWT secret/audience settings.
