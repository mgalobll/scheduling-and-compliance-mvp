from app.repositories.base import BaseRepository


class EmployeeRepository(BaseRepository):
    def list_for_location(self, location_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select e.*,
              coalesce(array_agg(er.role_id) filter (where er.role_id is not null), '{}') as role_ids
            from employees e
            left join employee_roles er on er.employee_id = e.id
            where e.location_id = %s
            group by e.id
            order by e.full_name asc
            """,
            (location_id,),
        )

    def get(self, employee_id: str) -> dict | None:
        return self.fetch_one(
            """
            select e.*,
              coalesce(array_agg(er.role_id) filter (where er.role_id is not null), '{}') as role_ids
            from employees e
            left join employee_roles er on er.employee_id = e.id
            where e.id = %s
            group by e.id
            """,
            (employee_id,),
        )

    def create(self, org_id: str, location_id: str, payload: dict) -> dict:
        created = self.fetch_one(
            """
            insert into employees (
              org_id, location_id, full_name, email, phone, is_active, max_hours_per_week
            )
            values (%s, %s, %s, %s, %s, %s, %s)
            returning id
            """,
            (
                org_id,
                location_id,
                payload["full_name"],
                payload.get("email"),
                payload.get("phone"),
                payload["is_active"],
                payload.get("max_hours_per_week"),
            ),
        )
        return self.get(created["id"])

    def update(self, employee_id: str, payload: dict) -> dict | None:
        updated = self.fetch_one(
            """
            update employees
            set full_name = %s,
                email = %s,
                phone = %s,
                is_active = %s,
                max_hours_per_week = %s,
                updated_at = now()
            where id = %s
            returning id
            """,
            (
                payload["full_name"],
                payload.get("email"),
                payload.get("phone"),
                payload["is_active"],
                payload.get("max_hours_per_week"),
                employee_id,
            ),
        )
        return self.get(updated["id"]) if updated else None

    def delete(self, employee_id: str) -> None:
        self.execute("delete from employees where id = %s", (employee_id,))

    def list_availability(self, employee_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select *
            from employee_availability
            where employee_id = %s
            order by day_of_week asc, start_time asc
            """,
            (employee_id,),
        )

    def replace_availability(self, employee_id: str, entries: list[dict]) -> list[dict]:
        self.execute("delete from employee_availability where employee_id = %s", (employee_id,))
        results: list[dict] = []
        for entry in entries:
            row = self.fetch_one(
                """
                insert into employee_availability (
                  employee_id, day_of_week, start_time, end_time, preference
                )
                values (%s, %s, %s, %s, %s)
                returning *
                """,
                (
                    employee_id,
                    entry["day_of_week"],
                    entry["start_time"],
                    entry["end_time"],
                    entry["preference"],
                ),
            )
            results.append(row)
        return results

    def list_role_ids(self, employee_id: str) -> list[str]:
        rows = self.fetch_all(
            "select role_id from employee_roles where employee_id = %s order by role_id asc",
            (employee_id,),
        )
        return [row["role_id"] for row in rows]

    def replace_roles(self, employee_id: str, role_ids: list[str]) -> list[str]:
        self.execute("delete from employee_roles where employee_id = %s", (employee_id,))
        for role_id in role_ids:
            self.execute(
                "insert into employee_roles (employee_id, role_id) values (%s, %s)",
                (employee_id, role_id),
            )
        return role_ids
