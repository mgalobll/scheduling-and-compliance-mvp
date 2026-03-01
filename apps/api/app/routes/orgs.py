from fastapi import APIRouter, Depends

from app.deps import CurrentUser, get_current_user
from app.repositories.org_repository import OrganizationRepository
from app.schemas.orgs import (
    LocationCreate,
    LocationRead,
    OrganizationCreate,
    OrganizationRead,
    RoleCreate,
    RoleRead,
)

router = APIRouter(prefix="/orgs", tags=["organizations"])
repository = OrganizationRepository()


@router.get("", response_model=list[OrganizationRead])
def list_orgs(current_user: CurrentUser = Depends(get_current_user)):
    return repository.list_for_user(current_user.user_id)


@router.post("", response_model=OrganizationRead)
def create_org(payload: OrganizationCreate, current_user: CurrentUser = Depends(get_current_user)):
    return repository.create(current_user.user_id, payload.name)


@router.get("/{org_id}/locations", response_model=list[LocationRead])
def list_locations(org_id: str, current_user: CurrentUser = Depends(get_current_user)):
    return repository.list_locations(org_id, current_user.user_id)


@router.post("/{org_id}/locations", response_model=LocationRead)
def create_location(
    org_id: str,
    payload: LocationCreate,
    current_user: CurrentUser = Depends(get_current_user),
):
    _ = current_user
    return repository.create_location(org_id, payload.name, payload.timezone)


@router.get("/{org_id}/roles", response_model=list[RoleRead])
def list_roles(org_id: str, current_user: CurrentUser = Depends(get_current_user)):
    return repository.list_roles(org_id, current_user.user_id)


@router.post("/{org_id}/roles", response_model=RoleRead)
def create_role(org_id: str, payload: RoleCreate, current_user: CurrentUser = Depends(get_current_user)):
    _ = current_user
    return repository.create_role(org_id, payload.name)

