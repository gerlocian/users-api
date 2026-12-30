from typing import Annotated

from fastapi import Depends, Request

from app.clock import Clock, get_clock
from app.config import Config, get_config
from app.services.authorization import Authorizer, ConfiguredAdministratorsAuthorizer
from app.services.unit_of_work import UnitOfWork
from app.services.users import UsersService
from app.storage import Storage


def get_unit_of_work(request: Request) -> UnitOfWork:
    storage: Storage = request.app.state.storage
    return storage.unit_of_work()


def get_authorizer(config: Annotated[Config, Depends(get_config)]) -> Authorizer:
    return ConfiguredAdministratorsAuthorizer(config.administrator_ids)


def get_users_service(
    uow: Annotated[UnitOfWork, Depends(get_unit_of_work)],
    authorizer: Annotated[Authorizer, Depends(get_authorizer)],
    clock: Annotated[Clock, Depends(get_clock)],
) -> UsersService:
    return UsersService(uow, authorizer, clock)
