from datetime import date, datetime

from pydantic import BaseModel


class CoverageTargetWrite(BaseModel):
    role_id: str
    day_of_week: int
    start_time: str
    end_time: str
    required_headcount: int


class CoverageTargetRead(CoverageTargetWrite):
    id: str
    location_id: str
    created_at: datetime
    updated_at: datetime


class ComplianceRuleWrite(BaseModel):
    rule_key: str
    config: dict


class ReplaceRulesRequest(BaseModel):
    rules: list[ComplianceRuleWrite]


class ComplianceRuleRead(ComplianceRuleWrite):
    id: str
    location_id: str
    created_at: datetime
    updated_at: datetime


class WeekCreate(BaseModel):
    week_start: date


class SchedulingWeekRead(BaseModel):
    id: str
    location_id: str
    week_start: date
    status: str
    created_by: str
    created_at: datetime
    updated_at: datetime


class ShiftWrite(BaseModel):
    role_id: str
    employee_id: str | None = None
    start_dt: datetime
    end_dt: datetime
    notes: str | None = None


class ShiftRead(ShiftWrite):
    id: str
    week_id: str
    role_name: str | None = None
    employee_name: str | None = None
    created_at: datetime
    updated_at: datetime


class ViolationRead(BaseModel):
    id: str
    week_id: str
    severity: str
    rule_key: str
    employee_id: str | None
    shift_ids: list[str]
    message: str
    details: dict
    suggested_fix_types: list[str] = []
    created_at: datetime | None = None


class ValidateResponse(BaseModel):
    violations: list[ViolationRead]


class ApplyFixRequest(BaseModel):
    violation_id: str
    fix_type: str
    params: dict | None = None


class PublishResponse(BaseModel):
    status: str
    violations: list[ViolationRead]


class WeekDetailResponse(BaseModel):
    id: str
    location_id: str
    week_start: date
    status: str
    shifts: list[ShiftRead]
    violations: list[ViolationRead]

