from dataclasses import replace
from uuid import UUID, uuid4

from app.clock import Clock
from app.domain.caller import Caller
from app.domain.errors import EmailAlreadyInUse, NotAllowed, NotAuthenticated, UserNotFound
from app.domain.users import Demographics, User, UserStatus, normalize_email
from app.services.authorization import Action, Authorizer
from app.services.unit_of_work import UnitOfWork


class UsersService:
    """The Directory's rules for Users."""

    def __init__(self, uow: UnitOfWork, authorizer: Authorizer, clock: Clock) -> None:
        self._uow = uow
        self._authorizer = authorizer
        self._clock = clock

    def create(self, caller: Caller, demographics: Demographics) -> User:
        self._authorize(caller, Action.CREATE_USER)
        email = normalize_email(demographics.email)
        user = User(
            id=uuid4(),
            demographics=replace(demographics, email=email),
            status=UserStatus.ACTIVE,
            created_at=self._clock.now(),
        )
        with self._uow as uow:
            # Checked here for a clear answer; the Repository still refuses a duplicate
            # that slips in between this check and the commit (two concurrent requests).
            if uow.users.get_by_email(email) is not None:
                raise EmailAlreadyInUse()
            uow.users.add(user)
            uow.commit()
        return user

    def get(self, caller: Caller, user_id: UUID) -> User:
        self._authorize(caller, Action.READ_USER)
        with self._uow as uow:
            user = uow.users.get(user_id)
        if user is None:
            raise UserNotFound()
        return user

    def _authorize(self, caller: Caller, action: Action) -> None:
        # Checked before anything is looked up, so a refused caller learns nothing.
        if caller.is_anonymous:
            raise NotAuthenticated()
        if not self._authorizer.may(caller, action):
            raise NotAllowed()
