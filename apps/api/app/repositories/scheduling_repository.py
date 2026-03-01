from datetime import date

from psycopg.types.json import Json

from app.repositories.base import BaseRepository


class SchedulingRepository(BaseRepository):
    def list_coverage_targets(self, location_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select *
            from coverage_targets
            where location_id = %s
            order by day_of_week asc, start_time asc
            """,
            (location_id,),
        )

    def replace_coverage_targets(self, location_id: str, entries: list[dict]) -> list[dict]:
        self.execute("delete from coverage_targets where location_id = %s", (location_id,))
        inserted: list[dict] = []
        for entry in entries:
            inserted.append(
                self.fetch_one(
                    """
                    insert into coverage_targets (
                      location_id, role_id, day_of_week, start_time, end_time, required_headcount
                    )
                    values (%s, %s, %s, %s, %s, %s)
                    returning *
                    """,
                    (
                        location_id,
                        entry["role_id"],
                        entry["day_of_week"],
                        entry["start_time"],
                        entry["end_time"],
                        entry["required_headcount"],
                    ),
                )
            )
        return inserted

    def list_rules(self, location_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select *
            from compliance_rules
            where location_id = %s
            order by rule_key asc
            """,
            (location_id,),
        )

    def replace_rules(self, location_id: str, rules: list[dict]) -> list[dict]:
        self.execute("delete from compliance_rules where location_id = %s", (location_id,))
        inserted: list[dict] = []
        for rule in rules:
            inserted.append(
                self.fetch_one(
                    """
                    insert into compliance_rules (location_id, rule_key, config)
                    values (%s, %s, %s::jsonb)
                    returning *
                    """,
                    (location_id, rule["rule_key"], Json(rule["config"])),
                )
            )
        return inserted

    def create_week(self, location_id: str, week_start: date, created_by: str) -> dict:
        existing = self.fetch_one(
            """
            select *
            from scheduling_weeks
            where location_id = %s and week_start = %s
            """,
            (location_id, week_start),
        )
        if existing:
            return existing
        return self.fetch_one(
            """
            insert into scheduling_weeks (location_id, week_start, created_by)
            values (%s, %s, %s)
            returning *
            """,
            (location_id, week_start, created_by),
        )

    def get_week(self, week_id: str) -> dict | None:
        return self.fetch_one("select * from scheduling_weeks where id = %s", (week_id,))

    def update_week_status(self, week_id: str, status: str) -> dict:
        return self.fetch_one(
            """
            update scheduling_weeks
            set status = %s, updated_at = now()
            where id = %s
            returning *
            """,
            (status, week_id),
        )

    def list_shifts(self, week_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select s.*, r.name as role_name, e.full_name as employee_name
            from shifts s
            join roles r on r.id = s.role_id
            left join employees e on e.id = s.employee_id
            where s.week_id = %s
            order by s.start_dt asc
            """,
            (week_id,),
        )

    def create_shift(self, week_id: str, payload: dict) -> dict:
        return self.fetch_one(
            """
            insert into shifts (week_id, role_id, employee_id, start_dt, end_dt, notes)
            values (%s, %s, %s, %s, %s, %s)
            returning *
            """,
            (
                week_id,
                payload["role_id"],
                payload.get("employee_id"),
                payload["start_dt"],
                payload["end_dt"],
                payload.get("notes"),
            ),
        )

    def update_shift(self, shift_id: str, payload: dict) -> dict:
        return self.fetch_one(
            """
            update shifts
            set role_id = %s,
                employee_id = %s,
                start_dt = %s,
                end_dt = %s,
                notes = %s,
                updated_at = now()
            where id = %s
            returning *
            """,
            (
                payload["role_id"],
                payload.get("employee_id"),
                payload["start_dt"],
                payload["end_dt"],
                payload.get("notes"),
                shift_id,
            ),
        )

    def delete_shift(self, shift_id: str) -> None:
        self.execute("delete from shifts where id = %s", (shift_id,))

    def clear_shifts(self, week_id: str) -> None:
        self.execute("delete from shifts where week_id = %s", (week_id,))

    def clear_violations(self, week_id: str) -> None:
        self.execute("delete from violations where week_id = %s", (week_id,))

    def insert_violation(self, week_id: str, violation: dict) -> dict:
        return self.fetch_one(
            """
            insert into violations (
              week_id, severity, rule_key, employee_id, shift_ids, message, details
            )
            values (%s, %s, %s, %s, %s::uuid[], %s, %s::jsonb)
            returning *
            """,
            (
                week_id,
                violation["severity"],
                violation["rule_key"],
                violation.get("employee_id"),
                violation["shift_ids"],
                violation["message"],
                Json(violation["details"]),
            ),
        )

    def list_violations(self, week_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select *
            from violations
            where week_id = %s
            order by created_at asc
            """,
            (week_id,),
        )

    def get_violation(self, violation_id: str) -> dict | None:
        return self.fetch_one("select * from violations where id = %s", (violation_id,))

    def list_location_employees(self, location_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select e.*,
              coalesce(array_agg(er.role_id) filter (where er.role_id is not null), '{}') as role_ids
            from employees e
            left join employee_roles er on er.employee_id = e.id
            where e.location_id = %s and e.is_active = true
            group by e.id
            order by e.full_name asc
            """,
            (location_id,),
        )

    def list_location_availability(self, location_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select ea.*
            from employee_availability ea
            join employees e on e.id = ea.employee_id
            where e.location_id = %s
            order by ea.day_of_week asc, ea.start_time asc
            """,
            (location_id,),
        )
