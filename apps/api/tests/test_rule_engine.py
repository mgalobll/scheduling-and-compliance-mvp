from datetime import UTC, datetime

from app.services.rule_engine import validate_schedule


def make_shift(shift_id: str, employee_id: str, start_hour: int, end_hour: int):
    return {
        "id": shift_id,
        "employee_id": employee_id,
        "start_dt": datetime(2026, 3, 2, start_hour, 0, tzinfo=UTC),
        "end_dt": datetime(2026, 3, 2, end_hour, 0, tzinfo=UTC),
    }


def test_min_rest_rule_flags_short_gap():
    shifts = [
        make_shift("shift-1", "employee-1", 8, 16),
        {
            "id": "shift-2",
            "employee_id": "employee-1",
            "start_dt": datetime(2026, 3, 3, 0, 0, tzinfo=UTC),
            "end_dt": datetime(2026, 3, 3, 8, 0, tzinfo=UTC),
        },
    ]
    employees = [{"id": "employee-1", "max_hours_per_week": 40}]
    rules = [{"rule_key": "MIN_REST_HOURS", "config": {"hours": 10}}]

    violations = validate_schedule(shifts, employees, rules)

    assert any(violation["rule_key"] == "MIN_REST_HOURS" for violation in violations)


def test_max_hours_rule_uses_employee_limit():
    shifts = [
        make_shift("shift-1", "employee-1", 8, 16),
        {
            "id": "shift-2",
            "employee_id": "employee-1",
            "start_dt": datetime(2026, 3, 3, 8, 0, tzinfo=UTC),
            "end_dt": datetime(2026, 3, 3, 16, 0, tzinfo=UTC),
        },
    ]
    employees = [{"id": "employee-1", "max_hours_per_week": 12}]
    rules = [{"rule_key": "MAX_HOURS_PER_WEEK", "config": {"hours": 40}}]

    violations = validate_schedule(shifts, employees, rules)

    assert any(violation["rule_key"] == "MAX_HOURS_PER_WEEK" for violation in violations)


def test_overlap_rule_detects_conflict():
    shifts = [
        make_shift("shift-1", "employee-1", 8, 14),
        make_shift("shift-2", "employee-1", 13, 18),
    ]

    violations = validate_schedule(shifts, [{"id": "employee-1", "max_hours_per_week": 40}], [])

    assert any(violation["rule_key"] == "OVERLAPPING_SHIFTS" for violation in violations)

