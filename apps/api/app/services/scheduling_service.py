from collections import defaultdict
from datetime import UTC, datetime, time, timedelta


class SchedulingService:
    def build_draft(
        self,
        week: dict,
        coverage_targets: list[dict],
        employees: list[dict],
        availability: list[dict],
        existing_shifts: list[dict] | None = None,
    ) -> list[dict]:
        availability_map = build_availability_map(availability)
        assigned_hours: dict[str, float] = defaultdict(float)
        shifts = existing_shifts[:] if existing_shifts else []
        for shift in shifts:
            if shift.get("employee_id"):
                assigned_hours[shift["employee_id"]] += duration_hours(shift)

        draft_shifts: list[dict] = []
        week_start = week["week_start"]

        for target in sorted(coverage_targets, key=lambda item: (item["day_of_week"], item["start_time"])):
            for _ in range(target["required_headcount"]):
                start_dt = combine_week_datetime(week_start, target["day_of_week"], target["start_time"])
                end_dt = combine_week_datetime(week_start, target["day_of_week"], target["end_time"])
                slot = {
                    "role_id": target["role_id"],
                    "employee_id": None,
                    "start_dt": start_dt,
                    "end_dt": end_dt,
                    "notes": None,
                }
                employee = self.choose_employee(slot, employees, availability_map, assigned_hours, shifts + draft_shifts)
                if employee:
                    slot["employee_id"] = employee["id"]
                    assigned_hours[employee["id"]] += duration_hours(slot)
                draft_shifts.append(slot)

        return draft_shifts

    def choose_employee(
        self,
        slot: dict,
        employees: list[dict],
        availability_map: dict[str, list[dict]],
        assigned_hours: dict[str, float],
        shifts: list[dict],
    ) -> dict | None:
        candidates: list[tuple[int, float, dict]] = []
        for employee in employees:
            if slot["role_id"] not in employee.get("role_ids", []):
                continue
            if not employee_is_available(employee["id"], slot, availability_map):
                continue
            if creates_overlap(employee["id"], slot, shifts):
                continue
            max_hours = employee.get("max_hours_per_week")
            if max_hours is not None and assigned_hours[employee["id"]] + duration_hours(slot) > max_hours:
                continue
            preferred_score = preference_score(employee["id"], slot, availability_map)
            candidates.append((preferred_score, assigned_hours[employee["id"]], employee))
        if not candidates:
            return None
        candidates.sort(key=lambda item: (item[0], item[1], item[2]["full_name"]))
        return candidates[0][2]


def build_availability_map(entries: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for entry in entries:
        grouped[entry["employee_id"]].append(entry)
    return grouped


def combine_week_datetime(week_start, day_of_week: int, raw_time: str) -> datetime:
    hours, minutes, *_ = raw_time.split(":")
    current_date = week_start + timedelta(days=day_of_week)
    return datetime.combine(current_date, time(int(hours), int(minutes), tzinfo=UTC))


def duration_hours(shift: dict) -> float:
    return (shift["end_dt"] - shift["start_dt"]).total_seconds() / 3600


def employee_is_available(employee_id: str, slot: dict, availability_map: dict[str, list[dict]]) -> bool:
    weekday = slot["start_dt"].weekday()
    entries = availability_map.get(employee_id, [])
    if not entries:
        return True
    slot_start = slot["start_dt"].time()
    slot_end = slot["end_dt"].time()
    allowed = False
    for entry in entries:
        if entry["day_of_week"] != weekday:
            continue
        if entry["preference"] == "unavailable":
            unavailable_start = parse_time(entry["start_time"])
            unavailable_end = parse_time(entry["end_time"])
            if slot_start >= unavailable_start and slot_end <= unavailable_end:
                return False
        if entry["preference"] in {"available", "preferred"}:
            available_start = parse_time(entry["start_time"])
            available_end = parse_time(entry["end_time"])
            if slot_start >= available_start and slot_end <= available_end:
                allowed = True
    return allowed or not any(entry["day_of_week"] == weekday for entry in entries)


def preference_score(employee_id: str, slot: dict, availability_map: dict[str, list[dict]]) -> int:
    weekday = slot["start_dt"].weekday()
    slot_start = slot["start_dt"].time()
    slot_end = slot["end_dt"].time()
    best = 1
    for entry in availability_map.get(employee_id, []):
        if entry["day_of_week"] != weekday:
            continue
        entry_start = parse_time(entry["start_time"])
        entry_end = parse_time(entry["end_time"])
        if slot_start >= entry_start and slot_end <= entry_end and entry["preference"] == "preferred":
            best = 0
    return best


def creates_overlap(employee_id: str, slot: dict, shifts: list[dict]) -> bool:
    for shift in shifts:
        if shift.get("employee_id") != employee_id:
            continue
        if shift["start_dt"] < slot["end_dt"] and shift["end_dt"] > slot["start_dt"]:
            return True
    return False


def parse_time(raw_time: str):
    hour, minute, *_ = raw_time.split(":")
    return time(int(hour), int(minute))

