from datetime import date

from app.services.scheduling_service import SchedulingService


def test_generator_assigns_available_employee():
    service = SchedulingService()
    week = {"week_start": date(2026, 3, 2)}
    coverage_targets = [
        {
            "role_id": "role-1",
            "day_of_week": 0,
            "start_time": "09:00:00",
            "end_time": "17:00:00",
            "required_headcount": 1,
        }
    ]
    employees = [
        {
            "id": "employee-1",
            "full_name": "Jordan Lee",
            "role_ids": ["role-1"],
            "max_hours_per_week": 40,
        }
    ]
    availability = [
        {
            "employee_id": "employee-1",
            "day_of_week": 0,
            "start_time": "09:00:00",
            "end_time": "17:00:00",
            "preference": "preferred",
        }
    ]

    shifts = service.build_draft(week, coverage_targets, employees, availability)

    assert shifts[0]["employee_id"] == "employee-1"
