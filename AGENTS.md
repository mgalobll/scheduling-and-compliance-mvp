# AGENTS.md — Shift Scheduling + Labor Compliance Optimizer

This project is an MVP SaaS tool for SMBs (restaurants, retail, clinics) in the US,
focused on fast weekly schedule generation and labor rule validation.

Primary principle: SIMPLE, EXPLAINABLE, SHIPPABLE.

We are NOT building:

- Enterprise workforce management
- Payroll system
- Legal advisory platform
- AI-heavy optimizer

We ARE building:

- A reliable weekly scheduler
- A configurable compliance rule engine
- A clean UX managers will actually use

---

1. ARCHITECTURE PRINCIPLES

---

Stack:

- Frontend: React + TypeScript (Vite)
- Backend: FastAPI
- DB/Auth: Supabase
- Hosting: Vercel (frontend) + Railway/Fly (backend preferred)

Guidelines:

- Keep business logic in backend services
- Keep frontend dumb where possible
- Rule engine must be deterministic and explainable
- No black-box AI for scheduling in V1

---

2. PROJECT STRUCTURE

---

/apps/web
/apps/api
/supabase
/docs

Backend structure:

api/
main.py
deps.py
routes/
services/
scheduling_service.py
rule_engine.py
db/
models/
schemas/

Never mix routing logic with business logic.

---

3. SCHEDULING ENGINE RULES

---

V1 scheduling must:

- Respect availability (hard constraint)
- Respect role eligibility
- Respect max hours per week
- Avoid overlapping shifts

Heuristic > Optimization.

DO NOT introduce:

- MILP solvers
- Genetic algorithms
- LLM-based scheduling
- Over-engineered constraint engines

Keep it readable and debuggable.

---

4. COMPLIANCE RULE ENGINE DESIGN

---

Rules must:

- Be configurable (stored in DB)
- Be pure functions
- Return structured violation objects

Each rule function:

- Takes list of shifts + employee data
- Returns list of violations

Violation must include:

- rule_key
- severity (error|warning)
- shift_ids
- employee_id (if relevant)
- message
- details (json)

Never hardcode NYC labor law text.
Always frame as "policy configuration".

Add disclaimer in UI footer:
"This tool does not constitute legal advice."

---

5. DATABASE RULES

---

- All tables use UUID PKs
- All tables include created_at
- Use RLS for org-level isolation
- NEVER expose service_role key to frontend
- Migrations must be committed in /supabase/migrations

Never modify schema manually in production.

---

6. API DESIGN STANDARDS

---

- All endpoints under /api
- Use Pydantic models
- All endpoints require JWT verification
- Standard error response format:

{
"error": {
"code": "ERROR_CODE",
"message": "Human readable",
"details": {}
}
}

No raw tracebacks in responses.

---

7. SECURITY REQUIREMENTS

---

- Backend verifies Supabase JWT on every request
- Authorization enforced via org_members table
- No cross-org data access
- Input validation on all write endpoints
- Rate limit schedule generation endpoint

---

8. TESTING REQUIREMENTS

---

Minimum required:

Backend:

- Unit tests for:
  - MIN_REST rule
  - MAX_HOURS rule
  - Overlapping shifts rule
  - Generator basic scenario
- API integration test for week generation

Frontend:

- Basic test for schedule grid render
- Basic test for violation panel render

---

9. PERFORMANCE RULES

---

- Do NOT regenerate schedule on every page load
- Cache violations per week after validation
- Avoid N+1 DB queries

---

10. MVP DEFINITION OF DONE

---

Feature is done when:

- Works end-to-end in UI
- Validates inputs
- Shows useful error messages
- Includes basic test
- No secrets committed
- README updated if needed

---

11. NON-GOALS FOR MVP

---

- No payroll export
- No time clock
- No SMS notifications
- No mobile app
- No advanced forecasting

Ship fast.
Keep scope tight.
Iterate with real users.
