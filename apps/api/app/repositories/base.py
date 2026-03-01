from app.db.client import get_cursor


class BaseRepository:
    def fetch_all(self, query: str, params: tuple = ()) -> list[dict]:
        with get_cursor() as cursor:
            cursor.execute(query, params)
            rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def fetch_one(self, query: str, params: tuple = ()) -> dict | None:
        with get_cursor() as cursor:
            cursor.execute(query, params)
            row = cursor.fetchone()
        return dict(row) if row else None

    def execute(self, query: str, params: tuple = ()) -> None:
        with get_cursor() as cursor:
            cursor.execute(query, params)

