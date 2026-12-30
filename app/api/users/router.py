from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response

from app.api.caller import get_caller
from app.api.dependencies import get_users_service
from app.api.users.schemas import CreateUserRequest, UserResponse
from app.domain.caller import Caller
from app.services.users import UsersService

router = APIRouter(prefix="/v1/users", tags=["users"])

CallerDep = Annotated[Caller, Depends(get_caller)]
ServiceDep = Annotated[UsersService, Depends(get_users_service)]


@router.post("", status_code=201)
def create_user(
    body: CreateUserRequest, response: Response, caller: CallerDep, service: ServiceDep
) -> UserResponse:
    """Administrator: create a User with their Demographics."""
    user = service.create(caller, body.to_domain())
    response.headers["Location"] = f"/v1/users/{user.id}"
    return UserResponse.from_domain(user)


@router.get("/{user_id}")
def get_user(user_id: UUID, caller: CallerDep, service: ServiceDep) -> UserResponse:
    """Administrator: read a User by id."""
    return UserResponse.from_domain(service.get(caller, user_id))
