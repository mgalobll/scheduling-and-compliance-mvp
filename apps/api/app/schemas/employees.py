from datetime import datetime

from pydantic import BaseModel, Field


class EmployeeCreate(BaseModel):
    full_name: str
    email: str | None = None
    phone: str | None = None
    is_active: bool = True
    max_hours_per_week: int | None = None


class EmployeeUpdate(EmployeeCreate):
    pass


class EmployeeRead(EmployeeCreate):
    id: str
    org_id: str
    location_id: str
    role_ids: list[str] = []
    created_at: datetime
    updated_at: datetime


class AvailabilityEntry(BaseModel):
    day_of_week: int = Field(ge=0, le=6)
    start_time: str
    end_time: str
    preference: str


class AvailabilityRead(AvailabilityEntry):
    id: str
    employee_id: str
    created_at: datetime
    updated_at: datetime


class EmployeeRolesReplace(BaseModel):
    role_ids: list[str] = []
