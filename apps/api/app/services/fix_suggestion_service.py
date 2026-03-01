from datetime import timedelta


def apply_fix(violation: dict, shifts: list[dict]) -> tuple[list[dict], bool]:
    fix_type = violation.get("fix_type")
    if fix_type == "shorten_shift":
        return shorten_shift(violation, shifts), True
    if fix_type == "move_shift_start":
        return move_shift_start(violation, shifts), True
    return shifts, False


def suggested_fix_types(violation: dict) -> list[str]:
    mapping = {
        "MEAL_BREAK_AFTER_HOURS": ["shorten_shift"],
        "MIN_REST_HOURS": ["move_shift_start"],
        "MAX_HOURS_PER_WEEK": ["shorten_shift"],
        "OVERLAPPING_SHIFTS": ["move_shift_start"],
    }
    return mapping.get(violation["rule_key"], [])


def shorten_shift(violation: dict, shifts: list[dict]) -> list[dict]:
    detail_hours = violation["details"].get("threshold_hours")
    if detail_hours is None:
        return shifts
    for shift in shifts:
        if shift["id"] == violation["shift_ids"][0]:
            shift["end_dt"] = shift["start_dt"] + timedelta(hours=float(detail_hours))
    return shifts


def move_shift_start(violation: dict, shifts: list[dict]) -> list[dict]:
    required_hours = violation["details"].get("required_hours")
    if required_hours is None or len(violation["shift_ids"]) < 2:
        return shifts
    previous_shift = next((shift for shift in shifts if shift["id"] == violation["shift_ids"][0]), None)
    target_shift = next((shift for shift in shifts if shift["id"] == violation["shift_ids"][1]), None)
    if previous_shift and target_shift:
        duration = target_shift["end_dt"] - target_shift["start_dt"]
        target_shift["start_dt"] = previous_shift["end_dt"] + timedelta(hours=float(required_hours))
        target_shift["end_dt"] = target_shift["start_dt"] + duration
    return shifts
