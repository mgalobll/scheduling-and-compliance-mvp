from fastapi import APIRouter, Depends

from app.deps import CurrentUser, get_current_user
from app.errors import NOT_FOUND, api_error
from app.repositories.employee_repository import EmployeeRepository
from app.repositories.org_repository import OrganizationRepository
from app.schemas.employees import (
    AvailabilityEntry,
    AvailabilityRead,
    EmployeeCreate,
    EmployeeRead,
    EmployeeRolesReplace,
    EmployeeUpdate,
)

router = APIRouter(tags=["employees"])
employee_repository = EmployeeRepository()
org_repository = OrganizationRepository()


@router.get("/locations/{location_id}/employees", response_model=list[EmployeeRead])
def list_employees(location_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return employee_repository.list_for_location(location_id)


@router.post("/locations/{location_id}/employees", response_model=EmployeeRead)
def create_employee(
    location_id: str,
    payload: EmployeeCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    location = org_repository.get_location(location_id)
    if not location:
        raise api_error("LOCATION_NOT_FOUND", "Location not found.", status_code=NOT_FOUND)
    return employee_repository.create(location["org_id"], location_id, payload.model_dump())


@router.put("/employees/{employee_id}", response_model=EmployeeRead)
def update_employee(
    employee_id: str,
    payload: EmployeeUpdate,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    employee = employee_repository.update(employee_id, payload.model_dump())
    if not employee:
        raise api_error("EMPLOYEE_NOT_FOUND", "Employee not found.", status_code=NOT_FOUND)
    return employee


@router.delete("/employees/{employee_id}")
def delete_employee(employee_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    employee_repository.delete(employee_id)
    return {"ok": True}


@router.get("/employees/{employee_id}/availability", response_model=list[AvailabilityRead])
def get_availability(employee_id: str, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return employee_repository.list_availability(employee_id)


@router.put("/employees/{employee_id}/availability", response_model=list[AvailabilityRead])
def replace_availability(
    employee_id: str,
    payload: list[AvailabilityEntry],
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    return employee_repository.replace_availability(
        employee_id, [entry.model_dump() for entry in payload]
    )


@router.put("/employees/{employee_id}/roles")
def replace_roles(
    employee_id: str,
    payload: EmployeeRolesReplace,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    return {"role_ids": employee_repository.replace_roles(employee_id, payload.role_ids)}

