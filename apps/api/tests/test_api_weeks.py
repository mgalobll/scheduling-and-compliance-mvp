import os

os.environ.setdefault("DATABASE_URL", "postgresql://postgres:postgres@localhost:54322/postgres")
os.environ.setdefault("SUPABASE_URL", "https://example.supabase.co")
os.environ.setdefault("SUPABASE_JWT_SECRET", "test-secret")
os.environ.setdefault("SUPABASE_JWT_AUDIENCE", "authenticated")

from fastapi.testclient import TestClient

from app.deps import CurrentUser, get_current_user
from app.main import app


def test_generate_week_endpoint(monkeypatch):
    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        user_id="user-1",
        email="manager@example.com",
    )
    monkeypatch.setattr("app.main.open_pool", lambda: None)
    monkeypatch.setattr("app.main.close_pool", lambda: None)
    monkeypatch.setattr(
        "app.routes.scheduling.week_service.generate",
        lambda week_id: [
            {
                "id": "shift-1",
                "week_id": week_id,
                "role_id": "role-1",
                "employee_id": "employee-1",
                "start_dt": "2026-03-02T09:00:00Z",
                "end_dt": "2026-03-02T17:00:00Z",
                "notes": None,
                "role_name": "Cashier",
                "employee_name": "Jordan Lee",
                "created_at": "2026-03-01T00:00:00Z",
                "updated_at": "2026-03-01T00:00:00Z",
            }
        ],
    )

    with TestClient(app) as client:
        response = client.post("/api/weeks/week-1/generate", headers={"Authorization": "Bearer fake"})

    app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()[0]["id"] == "shift-1"

