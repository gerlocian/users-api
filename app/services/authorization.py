from collections.abc import Iterable
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from app.domain.caller import Caller


class Action(StrEnum):
    """What a caller may be allowed to do. Values match the hub Permissions that
    replace the configured Administrator list in slice 9."""

    CREATE_USER = "users:create"
    READ_USER = "users:read"


class Authorizer(Protocol):
    def may(self, caller: Caller, action: Action) -> bool:
        """True only if `caller` may perform `action`. Anything unknown is denied."""
        ...


class ConfiguredAdministratorsAuthorizer:
    """Until Roles exist: the configured Administrators may perform every Administrator
    action, and nobody else may perform any."""

    ADMINISTRATOR_ACTIONS = frozenset({Action.CREATE_USER, Action.READ_USER})

    def __init__(self, administrator_ids: Iterable[UUID]) -> None:
        self._administrator_ids = frozenset(administrator_ids)

    def may(self, caller: Caller, action: Action) -> bool:
        return caller.user_id in self._administrator_ids and action in self.ADMINISTRATOR_ACTIONS
