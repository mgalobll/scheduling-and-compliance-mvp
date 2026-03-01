from app.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository):
    def list_for_user(self, user_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select o.*
            from organizations o
            join org_members om on om.org_id = o.id
            where om.user_id = %s
            order by o.created_at asc
            """,
            (user_id,),
        )

    def create(self, user_id: str, name: str) -> dict:
        organization = self.fetch_one(
            """
            insert into organizations (name)
            values (%s)
            returning *
            """,
            (name,),
        )
        self.execute(
            """
            insert into org_members (org_id, user_id, role)
            values (%s, %s, 'owner')
            """,
            (organization["id"], user_id),
        )
        return organization

    def get_location(self, location_id: str) -> dict | None:
        return self.fetch_one("select * from locations where id = %s", (location_id,))

    def list_locations(self, org_id: str, user_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select l.*
            from locations l
            join org_members om on om.org_id = l.org_id
            where l.org_id = %s and om.user_id = %s
            order by l.created_at asc
            """,
            (org_id, user_id),
        )

    def create_location(self, org_id: str, name: str, timezone: str) -> dict:
        return self.fetch_one(
            """
            insert into locations (org_id, name, timezone)
            values (%s, %s, %s)
            returning *
            """,
            (org_id, name, timezone),
        )

    def list_roles(self, org_id: str, user_id: str) -> list[dict]:
        return self.fetch_all(
            """
            select r.*
            from roles r
            join org_members om on om.org_id = r.org_id
            where r.org_id = %s and om.user_id = %s
            order by r.name asc
            """,
            (org_id, user_id),
        )

    def create_role(self, org_id: str, name: str) -> dict:
        return self.fetch_one(
            """
            insert into roles (org_id, name)
            values (%s, %s)
            returning *
            """,
            (org_id, name),
        )

