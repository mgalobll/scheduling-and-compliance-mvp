from datetime import datetime

from pydantic import BaseModel


class OrganizationCreate(BaseModel):
    name: str


class OrganizationRead(BaseModel):
    id: str
    name: str
    created_at: datetime
    updated_at: datetime


class LocationCreate(BaseModel):
    name: str
    timezone: str = "America/New_York"


class LocationRead(LocationCreate):
    id: str
    org_id: str
    created_at: datetime
    updated_at: datetime


class RoleCreate(BaseModel):
    name: str


class RoleRead(RoleCreate):
    id: str
    org_id: str
    created_at: datetime
    updated_at: datetime

