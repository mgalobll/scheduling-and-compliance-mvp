from collections import defaultdict
from dataclasses import dataclass
from datetime import timedelta


@dataclass(slots=True)
class RuleContext:
    shifts: list[dict]
    employees: dict[str, dict]
    rules: dict[str, dict]


def validate_schedule(shifts: list[dict], employees: list[dict], rules: list[dict]) -> list[dict]:
    employee_lookup = {employee["id"]: employee for employee in employees}
    rule_lookup = {rule["rule_key"]: rule["config"] for rule in rules}
    context = RuleContext(
        shifts=sorted(shifts, key=lambda shift: shift["start_dt"]),
        employees=employee_lookup,
        rules=rule_lookup,
    )

    violations: list[dict] = []
    violations.extend(check_overlapping_shifts(context))
    violations.extend(check_min_rest(context))
    violations.extend(check_max_hours_per_week(context))
    violations.extend(check_meal_break(context))
    return violations


def check_overlapping_shifts(context: RuleContext) -> list[dict]:
    violations: list[dict] = []
    grouped: dict[str, list[dict]] = defaultdict(list)
    for shift in context.shifts:
        if shift.get("employee_id"):
            grouped[shift["employee_id"]].append(shift)
    for employee_id, shifts in grouped.items():
        ordered = sorted(shifts, key=lambda item: item["start_dt"])
        for current, nxt in zip(ordered, ordered[1:]):
            if current["end_dt"] > nxt["start_dt"]:
                violations.append(
                    violation(
                        "OVERLAPPING_SHIFTS",
                        "error",
                        [current["id"], nxt["id"]],
                        employee_id,
                        "Employee has overlapping shifts.",
                        {
                            "current_start": current["start_dt"].isoformat(),
                            "next_start": nxt["start_dt"].isoformat(),
                        },
                    )
                )
    return violations


def check_min_rest(context: RuleContext) -> list[dict]:
    minimum_hours = float(context.rules.get("MIN_REST_HOURS", {}).get("hours", 10))
    minimum_rest = timedelta(hours=minimum_hours)
    violations: list[dict] = []
    grouped: dict[str, list[dict]] = defaultdict(list)
    for shift in context.shifts:
        if shift.get("employee_id"):
            grouped[shift["employee_id"]].append(shift)
    for employee_id, shifts in grouped.items():
        ordered = sorted(shifts, key=lambda item: item["start_dt"])
        for current, nxt in zip(ordered, ordered[1:]):
            rest_time = nxt["start_dt"] - current["end_dt"]
            if rest_time < minimum_rest:
                violations.append(
                    violation(
                        "MIN_REST_HOURS",
                        "error",
                        [current["id"], nxt["id"]],
                        employee_id,
                        "Employee does not have the required rest between shifts.",
                        {
                            "required_hours": minimum_hours,
                            "actual_hours": round(rest_time.total_seconds() / 3600, 2),
                        },
                    )
                )
    return violations


def check_max_hours_per_week(context: RuleContext) -> list[dict]:
    location_default = int(context.rules.get("MAX_HOURS_PER_WEEK", {}).get("hours", 40))
    totals: dict[str, float] = defaultdict(float)
    shift_map: dict[str, list[str]] = defaultdict(list)
    for shift in context.shifts:
        employee_id = shift.get("employee_id")
        if not employee_id:
            continue
        duration_hours = (shift["end_dt"] - shift["start_dt"]).total_seconds() / 3600
        totals[employee_id] += duration_hours
        shift_map[employee_id].append(shift["id"])
    violations: list[dict] = []
    for employee_id, total in totals.items():
        employee = context.employees.get(employee_id, {})
        limit = employee.get("max_hours_per_week") or location_default
        if total > limit:
            violations.append(
                violation(
                    "MAX_HOURS_PER_WEEK",
                    "error",
                    shift_map[employee_id],
                    employee_id,
                    "Employee exceeds configured max hours for the week.",
                    {
                        "limit_hours": limit,
                        "assigned_hours": round(total, 2),
                    },
                )
            )
    return violations


def check_meal_break(context: RuleContext) -> list[dict]:
    threshold = float(context.rules.get("MEAL_BREAK_AFTER_HOURS", {}).get("hours", 6))
    violations: list[dict] = []
    for shift in context.shifts:
        duration_hours = (shift["end_dt"] - shift["start_dt"]).total_seconds() / 3600
        if duration_hours > threshold:
            violations.append(
                violation(
                    "MEAL_BREAK_AFTER_HOURS",
                    "warning",
                    [shift["id"]],
                    shift.get("employee_id"),
                    "Shift exceeds configured meal-break threshold.",
                    {
                        "threshold_hours": threshold,
                        "shift_hours": round(duration_hours, 2),
                    },
                )
            )
    return violations


def violation(
    rule_key: str,
    severity: str,
    shift_ids: list[str],
    employee_id: str | None,
    message: str,
    details: dict,
) -> dict:
    return {
        "rule_key": rule_key,
        "severity": severity,
        "shift_ids": shift_ids,
        "employee_id": employee_id,
        "message": message,
        "details": details,
    }
