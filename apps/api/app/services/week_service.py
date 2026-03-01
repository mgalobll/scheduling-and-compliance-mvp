from app.errors import FORBIDDEN, NOT_FOUND, api_error
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.org_repository import OrganizationRepository
from app.repositories.scheduling_repository import SchedulingRepository
from app.services.fix_suggestion_service import suggested_fix_types
from app.services.rule_engine import validate_schedule
from app.services.scheduling_service import SchedulingService


class WeekService:
    def __init__(self) -> None:
        self.org_repository = OrganizationRepository()
        self.employee_repository = EmployeeRepository()
        self.scheduling_repository = SchedulingRepository()
        self.scheduling_service = SchedulingService()

    def ensure_location_access(self, location_id: str, user_org_ids: set[str]) -> dict:
        location = self.org_repository.get_location(location_id)
        if not location:
            raise api_error("LOCATION_NOT_FOUND", "Location not found.", status_code=NOT_FOUND)
        if location["org_id"] not in user_org_ids:
            raise api_error("FORBIDDEN", "Location access denied.", status_code=FORBIDDEN)
        return location

    def week_detail(self, week_id: str) -> dict:
        week = self.scheduling_repository.get_week(week_id)
        if not week:
            raise api_error("WEEK_NOT_FOUND", "Scheduling week not found.", status_code=NOT_FOUND)
        shifts = self.scheduling_repository.list_shifts(week_id)
        violations = self.decorate_violations(self.scheduling_repository.list_violations(week_id))
        return {
            **week,
            "shifts": shifts,
            "violations": violations,
        }

    def generate(self, week_id: str) -> list[dict]:
        week = self.scheduling_repository.get_week(week_id)
        if not week:
            raise api_error("WEEK_NOT_FOUND", "Scheduling week not found.", status_code=NOT_FOUND)
        location_id = week["location_id"]
        coverage_targets = self.scheduling_repository.list_coverage_targets(location_id)
        employees = self.scheduling_repository.list_location_employees(location_id)
        availability = self.scheduling_repository.list_location_availability(location_id)

        self.scheduling_repository.clear_shifts(week_id)
        shifts = self.scheduling_service.build_draft(week, coverage_targets, employees, availability)
        created: list[dict] = []
        for shift in shifts:
            created.append(self.scheduling_repository.create_shift(week_id, shift))
        return self.scheduling_repository.list_shifts(week_id)

    def validate(self, week_id: str) -> list[dict]:
        week = self.scheduling_repository.get_week(week_id)
        if not week:
            raise api_error("WEEK_NOT_FOUND", "Scheduling week not found.", status_code=NOT_FOUND)
        location_id = week["location_id"]
        shifts = self.scheduling_repository.list_shifts(week_id)
        employees = self.scheduling_repository.list_location_employees(location_id)
        rules = self.scheduling_repository.list_rules(location_id)
        violations = validate_schedule(shifts, employees, rules)

        self.scheduling_repository.clear_violations(week_id)
        stored: list[dict] = []
        for item in violations:
            stored.append(self.scheduling_repository.insert_violation(week_id, item))
        return self.decorate_violations(stored)

    def publish(self, week_id: str) -> dict:
        violations = self.validate(week_id)
        if any(violation["severity"] == "error" for violation in violations):
            raise api_error(
                "PUBLISH_BLOCKED",
                "Resolve schedule errors before publishing.",
                {"violation_count": len(violations)},
            )
        week = self.scheduling_repository.update_week_status(week_id, "published")
        return {"status": week["status"], "violations": violations}

    def list_violations(self, week_id: str) -> list[dict]:
        return self.decorate_violations(self.scheduling_repository.list_violations(week_id))

    def decorate_violations(self, violations: list[dict]) -> list[dict]:
        for violation in violations:
            violation["suggested_fix_types"] = suggested_fix_types(violation)
        return violations

