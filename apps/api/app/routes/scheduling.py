from fastapi import APIRouter, Depends

from app.deps import CurrentUser, get_current_user
from app.errors import NOT_FOUND, api_error
from app.repositories.scheduling_repository import SchedulingRepository
from app.schemas.scheduling import (
    ApplyFixRequest,
    ComplianceRuleRead,
    CoverageTargetRead,
    CoverageTargetWrite,
    PublishResponse,
    ReplaceRulesRequest,
    SchedulingWeekRead,
    ShiftRead,
    ShiftWrite,
    ValidateResponse,
    ViolationRead,
    WeekCreate,
    WeekDetailResponse,
)
from app.services.fix_suggestion_service import apply_fix
from app.services.week_service import WeekService

router = APIRouter(tags=["scheduling"])
repository = SchedulingRepository()
week_service = WeekService()


@router.get("/locations/{location_id}/coverage-targets", response_model=list[CoverageTargetRead])
def list_coverage_targets(location_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return repository.list_coverage_targets(location_id)


@router.put("/locations/{location_id}/coverage-targets", response_model=list[CoverageTargetRead])
def replace_coverage_targets(
    location_id: str,
    payload: list[CoverageTargetWrite],
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    return repository.replace_coverage_targets(location_id, [item.model_dump() for item in payload])


@router.get("/locations/{location_id}/rules", response_model=list[ComplianceRuleRead])
def list_rules(location_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return repository.list_rules(location_id)


@router.put("/locations/{location_id}/rules", response_model=list[ComplianceRuleRead])
def replace_rules(
    location_id: str,
    payload: ReplaceRulesRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    return repository.replace_rules(location_id, [rule.model_dump(mode="json") for rule in payload.rules])


@router.post("/locations/{location_id}/weeks", response_model=SchedulingWeekRead)
def create_week(
    location_id: str,
    payload: WeekCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    return repository.create_week(location_id, payload.week_start, current_user.user_id)


@router.get("/weeks/{week_id}", response_model=WeekDetailResponse)
def get_week(week_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return week_service.week_detail(week_id)


@router.get("/weeks/{week_id}/shifts", response_model=list[ShiftRead])
def list_shifts(week_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return repository.list_shifts(week_id)


@router.post("/weeks/{week_id}/shifts", response_model=ShiftRead)
def create_shift(
    week_id: str,
    payload: ShiftWrite,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    shift = repository.create_shift(week_id, payload.model_dump())
    rows = repository.list_shifts(week_id)
    return next(row for row in rows if row["id"] == shift["id"])


@router.put("/shifts/{shift_id}", response_model=ShiftRead)
def update_shift(
    shift_id: str,
    payload: ShiftWrite,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    shift = repository.update_shift(shift_id, payload.model_dump())
    if not shift:
        raise api_error("SHIFT_NOT_FOUND", "Shift not found.", status_code=NOT_FOUND)
    rows = repository.list_shifts(shift["week_id"])
    return next(row for row in rows if row["id"] == shift_id)


@router.delete("/shifts/{shift_id}")
def delete_shift(shift_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    repository.delete_shift(shift_id)
    return {"ok": True}


@router.post("/weeks/{week_id}/generate", response_model=list[ShiftRead])
def generate_week(week_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return week_service.generate(week_id)


@router.post("/weeks/{week_id}/validate", response_model=ValidateResponse)
def validate_week(week_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return {"violations": week_service.validate(week_id)}


@router.post("/weeks/{week_id}/publish", response_model=PublishResponse)
def publish_week(week_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return week_service.publish(week_id)


@router.get("/weeks/{week_id}/violations", response_model=list[ViolationRead])
def get_violations(week_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return week_service.list_violations(week_id)


@router.post("/weeks/{week_id}/apply-fix", response_model=ValidateResponse)
def apply_violation_fix(
    week_id: str,
    payload: ApplyFixRequest,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    violation = repository.get_violation(payload.violation_id)
    if not violation:
        raise api_error("VIOLATION_NOT_FOUND", "Violation not found.", status_code=NOT_FOUND)
    shifts = repository.list_shifts(week_id)
    indexed = {shift["id"]: shift for shift in shifts}
    violation["fix_type"] = payload.fix_type
    updated_shifts, changed = apply_fix(violation, list(indexed.values()))
    if changed:
        for shift in updated_shifts:
            repository.update_shift(
                shift["id"],
                {
                    "role_id": shift["role_id"],
                    "employee_id": shift.get("employee_id"),
                    "start_dt": shift["start_dt"],
                    "end_dt": shift["end_dt"],
                    "notes": shift.get("notes"),
                },
            )
    violations = week_service.validate(week_id)
    return {"violations": violations}
